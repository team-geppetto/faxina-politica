from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, date, datetime
from pathlib import Path
from statistics import mean
from urllib.parse import parse_qs, urlparse

from poligrafo_politico.camara import CAMARA_BASE_URL, CamaraClient, HttpConfig
from poligrafo_politico.io import read_json, write_json

SUBSTANTIVE_PROPOSITION_TYPES = {"PEC", "PL", "PLP", "PDC", "PDL", "PRC", "PFC"}
PERFORMANCE_WEIGHTS = {
    "events": 0.25,
    "speeches": 0.20,
    "propositions": 0.35,
    "bodies": 0.20,
}


def count_deliberative_events(events: list[dict]) -> int:
    return sum(
        1
        for event in events
        if "deliberativa" in str(event.get("descricaoTipo") or event.get("descricao") or "").lower()
    )


def count_substantive_propositions(propositions: list[dict]) -> int:
    return sum(
        1
        for proposition in propositions
        if str(proposition.get("siglaTipo") or "").upper() in SUBSTANTIVE_PROPOSITION_TYPES
    )


def count_titular_bodies(bodies: list[dict]) -> int:
    return sum(1 for body in bodies if str(body.get("titulo") or "").lower() == "titular")


def count_paginated_endpoint(client: CamaraClient, endpoint: str, params: dict) -> int:
    count_params = {**params, "itens": 1, "pagina": 1}
    page = client.request_json(client.build_url(endpoint, count_params))
    records = page.get("dados", [])

    if not records:
        return 0

    for link in page.get("links", []):
        if link.get("rel") == "last" and link.get("href"):
            query = parse_qs(urlparse(link["href"]).query)
            return int(query.get("pagina", [len(records)])[0])

    return len(records)


def count_or_fetch_events(
    client,
    deputy_id: int,
    start_date: str,
    end_date: str,
) -> tuple[int, int | None]:
    if hasattr(client, "request_json") and hasattr(client, "build_url"):
        event_count = count_paginated_endpoint(
            client,
            f"/deputados/{deputy_id}/eventos",
            {"dataInicio": start_date, "dataFim": end_date},
        )
        return event_count, None

    events = client.fetch_deputy_events(deputy_id, start_date, end_date)
    return len(events), count_deliberative_events(events)


def count_or_fetch_speeches(client, deputy_id: int, start_date: str, end_date: str) -> int:
    if hasattr(client, "request_json") and hasattr(client, "build_url"):
        return count_paginated_endpoint(
            client,
            f"/deputados/{deputy_id}/discursos",
            {"dataInicio": start_date, "dataFim": end_date},
        )

    return len(client.fetch_deputy_speeches(deputy_id, start_date, end_date))


def calculate_indexes(records: list[dict]) -> list[dict]:
    averages = {
        "event_count": safe_mean(record["event_count"] for record in records),
        "speech_count": safe_mean(record["speech_count"] for record in records),
        "authored_proposition_count": safe_mean(
            record["authored_proposition_count"] for record in records
        ),
        "committee_membership_count": safe_mean(
            record["committee_membership_count"] for record in records
        ),
    }

    for record in records:
        weighted_ratio = (
            PERFORMANCE_WEIGHTS["events"]
            * capped_ratio(record["event_count"], averages["event_count"])
            + PERFORMANCE_WEIGHTS["speeches"]
            * capped_ratio(record["speech_count"], averages["speech_count"])
            + PERFORMANCE_WEIGHTS["propositions"]
            * capped_ratio(
                record["authored_proposition_count"],
                averages["authored_proposition_count"],
            )
            + PERFORMANCE_WEIGHTS["bodies"]
            * capped_ratio(
                record["committee_membership_count"],
                averages["committee_membership_count"],
            )
        )
        record["productivity_index"] = round(weighted_ratio * 1000)
        record["peer_averages"] = {key: round(value, 2) for key, value in averages.items()}

    return records


def capped_ratio(value: float, average: float) -> float:
    if average <= 0:
        return 1 if value > 0 else 0

    return min(value / average, 1.5) / 1.5


def safe_mean(values) -> float:
    materialized = list(values)
    return mean(materialized) if materialized else 0.0


def build_performance_record(
    client: CamaraClient,
    deputy: dict,
    year: int,
    start_date: str,
    end_date: str,
    page_size: int,
) -> dict:
    deputy_id = int(deputy["id"])
    event_count, deliberative_event_count = count_or_fetch_events(
        client,
        deputy_id,
        start_date,
        end_date,
    )
    speech_count = count_or_fetch_speeches(client, deputy_id, start_date, end_date)
    bodies = client.fetch_deputy_bodies(deputy_id, start_date, end_date, page_size=page_size)
    propositions = client.fetch_deputy_authored_propositions(
        deputy_id,
        year,
        page_size=page_size,
    )

    return {
        "deputy_id": deputy_id,
        "name": deputy.get("name"),
        "party": deputy.get("party"),
        "state": deputy.get("state"),
        "year": year,
        "period": {
            "start_date": start_date,
            "end_date": end_date,
        },
        "event_count": event_count,
        "deliberative_event_count": deliberative_event_count,
        "speech_count": speech_count,
        "authored_proposition_count": len(propositions),
        "substantive_proposition_count": count_substantive_propositions(propositions),
        "committee_membership_count": len(bodies),
        "titular_committee_count": count_titular_bodies(bodies),
        "attendance": {
            "participation_event_count": event_count,
            "absence_count": None,
            "unjustified_absence_count": None,
            "status": "absence_endpoint_not_available_in_current_dados_abertos_shape",
        },
        "vacation_or_recess": {
            "individual_vacation_count": None,
            "status": "individual_vacation_data_not_available",
            "note": (
                "Deputados não têm férias individuais inferidas por este ETL; "
                "monitorar recesso parlamentar quando houver fonte oficial estruturada."
            ),
        },
    }


def build_payload(
    client: CamaraClient,
    deputies: list[dict],
    year: int,
    start_date: str,
    end_date: str,
    page_size: int = 100,
    limit: int | None = None,
    workers: int = 4,
) -> dict:
    selected_deputies = deputies[:limit] if limit else deputies

    def build_record(deputy: dict) -> dict:
        return build_performance_record(
            client,
            deputy,
            year=year,
            start_date=start_date,
            end_date=end_date,
            page_size=page_size,
        )

    records = []
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {
            executor.submit(build_record, deputy): deputy
            for deputy in selected_deputies
        }
        for completed, future in enumerate(as_completed(futures), start=1):
            deputy = futures[future]
            try:
                records.append(future.result())
            except Exception as error:
                records.append(build_error_record(deputy, year, start_date, end_date, error))
            if completed % 25 == 0 or completed == len(futures):
                print(f"Performance progress: {completed}/{len(futures)}")

    return {
        "source": "camara_dados_abertos",
        "generated_at": datetime.now(UTC).isoformat(),
        "year": year,
        "period": {
            "start_date": start_date,
            "end_date": end_date,
        },
        "count": len(records),
        "methodology": {
            "productivity_index": (
                "Índice relativo 0-1000 calculado contra a média dos deputados extraídos."
            ),
            "weights": PERFORMANCE_WEIGHTS,
            "absence_limit": "Faltas não são inferidas sem endpoint oficial validado.",
            "vacation_limit": (
                "Férias individuais não são inferidas; recesso parlamentar deve ser "
                "tratado como calendário institucional."
            ),
        },
        "records": calculate_indexes(records),
    }


def build_error_record(
    deputy: dict,
    year: int,
    start_date: str,
    end_date: str,
    error: Exception,
) -> dict:
    return {
        "deputy_id": int(deputy["id"]),
        "name": deputy.get("name"),
        "party": deputy.get("party"),
        "state": deputy.get("state"),
        "year": year,
        "period": {"start_date": start_date, "end_date": end_date},
        "event_count": 0,
        "deliberative_event_count": None,
        "speech_count": 0,
        "authored_proposition_count": 0,
        "substantive_proposition_count": 0,
        "committee_membership_count": 0,
        "titular_committee_count": 0,
        "attendance": {
            "participation_event_count": 0,
            "absence_count": None,
            "unjustified_absence_count": None,
            "status": "error_collecting_performance",
        },
        "vacation_or_recess": {
            "individual_vacation_count": None,
            "status": "individual_vacation_data_not_available",
        },
        "collection_error": str(error),
    }


def parse_args() -> argparse.Namespace:
    today = date.today()
    parser = argparse.ArgumentParser(description="Build deputy performance metrics.")
    parser.add_argument(
        "--deputies",
        default="data/deputies_enriched.json",
        help="Input enriched deputies JSON.",
    )
    parser.add_argument("--output", default="data/performance.json", help="Output JSON path.")
    parser.add_argument("--year", type=int, default=today.year, help="Reference year.")
    parser.add_argument(
        "--start-date",
        default=f"{today.year}-01-01",
        help="Start date YYYY-MM-DD.",
    )
    parser.add_argument("--end-date", default=today.isoformat(), help="End date YYYY-MM-DD.")
    parser.add_argument("--base-url", default=CAMARA_BASE_URL, help="Câmara API base URL.")
    parser.add_argument("--page-size", type=int, default=100, help="API page size.")
    parser.add_argument("--limit", type=int, default=None, help="Optional deputy limit.")
    parser.add_argument("--workers", type=int, default=4, help="Concurrent API workers.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    deputies_payload = read_json(Path(args.deputies))
    client = CamaraClient(base_url=args.base_url, config=HttpConfig())
    payload = build_payload(
        client,
        deputies_payload["deputies"],
        year=args.year,
        start_date=args.start_date,
        end_date=args.end_date,
        page_size=args.page_size,
        limit=args.limit,
        workers=args.workers,
    )
    write_json(Path(args.output), payload)
    print(f"Wrote performance data for {payload['count']} deputies to {args.output}")


if __name__ == "__main__":
    main()
