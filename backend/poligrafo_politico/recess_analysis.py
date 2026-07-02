from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, date, datetime
from pathlib import Path

from poligrafo_politico.camara import CAMARA_BASE_URL, CamaraClient, HttpConfig
from poligrafo_politico.io import read_json, write_json
from poligrafo_politico.performance import count_paginated_endpoint

RECESS_SOURCE_URL = "https://legis.senado.leg.br/norma/579494/publicacao/16434817"


def build_recess_periods(year: int, analysis_end_date: str | None = None) -> list[dict]:
    periods = [
        {
            "label": "summer_recess_continuation",
            "start_date": date(year, 1, 1),
            "end_date": date(year, 2, 1),
        },
        {
            "label": "midyear_recess",
            "start_date": date(year, 7, 18),
            "end_date": date(year, 7, 31),
        },
        {
            "label": "year_end_recess",
            "start_date": date(year, 12, 23),
            "end_date": date(year, 12, 31),
        },
    ]
    end_limit = date.fromisoformat(analysis_end_date) if analysis_end_date else None
    filtered_periods = []

    for period in periods:
        if end_limit and period["start_date"] > end_limit:
            continue
        actual_end_date = min(period["end_date"], end_limit) if end_limit else period["end_date"]
        filtered_periods.append(
            {
                "label": period["label"],
                "start_date": period["start_date"].isoformat(),
                "end_date": actual_end_date.isoformat(),
            }
        )

    return filtered_periods


def is_date_in_periods(value: str | None, periods: list[dict]) -> bool:
    if not value:
        return False

    current_date = date.fromisoformat(value[:10])
    return any(
        date.fromisoformat(period["start_date"])
        <= current_date
        <= date.fromisoformat(period["end_date"])
        for period in periods
    )


def sum_recess_expenses(expenses: list[dict], periods: list[dict]) -> dict[int, dict]:
    totals: dict[int, dict] = {}

    for expense in expenses:
        deputy_id = int(expense["deputy_id"])
        net_value = float(expense.get("net_value") or 0)
        record = totals.setdefault(
            deputy_id,
            {
                "recess_expenses": 0.0,
                "non_recess_expenses": 0.0,
                "recess_document_count": 0,
                "non_recess_document_count": 0,
            },
        )

        if is_date_in_periods(expense.get("document_date"), periods):
            record["recess_expenses"] += net_value
            record["recess_document_count"] += 1
        else:
            record["non_recess_expenses"] += net_value
            record["non_recess_document_count"] += 1

    for record in totals.values():
        total = record["recess_expenses"] + record["non_recess_expenses"]
        record["recess_expenses"] = round(record["recess_expenses"], 2)
        record["non_recess_expenses"] = round(record["non_recess_expenses"], 2)
        record["recess_expense_share"] = round(record["recess_expenses"] / total, 4) if total else 0

    return totals


def count_recess_activity(
    client: CamaraClient,
    deputy_id: int,
    periods: list[dict],
) -> dict:
    event_count = 0
    speech_count = 0

    for period in periods:
        params = {"dataInicio": period["start_date"], "dataFim": period["end_date"]}
        event_count += count_paginated_endpoint(client, f"/deputados/{deputy_id}/eventos", params)
        speech_count += count_paginated_endpoint(
            client,
            f"/deputados/{deputy_id}/discursos",
            params,
        )

    return {
        "recess_event_count": event_count,
        "recess_speech_count": speech_count,
        "recess_activity_count": event_count + speech_count,
    }


def classify_recess_signal(recess_expenses: float, activity_count: int) -> str:
    if recess_expenses <= 0:
        return "no_recess_spending"
    if activity_count <= 0:
        return "spending_without_recorded_activity"
    if recess_expenses / activity_count >= 10000:
        return "high_spending_per_recorded_activity"
    return "spending_with_recorded_activity"


def build_recess_record(
    client: CamaraClient,
    deputy: dict,
    expense_summary: dict,
    performance_by_id: dict[int, dict],
    periods: list[dict],
    year: int,
) -> dict:
    deputy_id = int(deputy["id"])
    activity = count_recess_activity(client, deputy_id, periods)
    recess_expenses = float(expense_summary.get("recess_expenses", 0))
    activity_count = int(activity["recess_activity_count"])
    productivity_index = performance_by_id.get(deputy_id, {}).get("productivity_index")

    return {
        "deputy_id": deputy_id,
        "name": deputy.get("name"),
        "party": deputy.get("party"),
        "state": deputy.get("state"),
        "year": year,
        "recess_expenses": recess_expenses,
        "non_recess_expenses": expense_summary.get("non_recess_expenses", 0),
        "recess_expense_share": expense_summary.get("recess_expense_share", 0),
        "recess_document_count": expense_summary.get("recess_document_count", 0),
        "non_recess_document_count": expense_summary.get("non_recess_document_count", 0),
        **activity,
        "productivity_index": productivity_index,
        "recess_spend_per_activity": round(recess_expenses / activity_count, 2)
        if activity_count
        else None,
        "recess_spend_per_productivity_point": round(recess_expenses / productivity_index, 2)
        if productivity_index
        else None,
        "recess_signal": classify_recess_signal(recess_expenses, activity_count),
    }


def build_payload(
    client: CamaraClient,
    deputies: list[dict],
    expenses: list[dict],
    performance_records: list[dict],
    year: int,
    analysis_end_date: str | None = None,
    limit: int | None = None,
    workers: int = 4,
) -> dict:
    periods = build_recess_periods(year, analysis_end_date)
    selected_deputies = deputies[:limit] if limit else deputies
    expenses_by_deputy = sum_recess_expenses(expenses, periods)
    performance_by_id = {int(record["deputy_id"]): record for record in performance_records}
    records = []

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {
            executor.submit(
                build_recess_record,
                client,
                deputy,
                expenses_by_deputy.get(int(deputy["id"]), {}),
                performance_by_id,
                periods,
                year,
            ): deputy
            for deputy in selected_deputies
        }
        for completed, future in enumerate(as_completed(futures), start=1):
            deputy = futures[future]
            try:
                records.append(future.result())
            except Exception as error:
                records.append(build_error_record(deputy, year, error))
            if completed % 50 == 0 or completed == len(futures):
                print(f"Recess analysis progress: {completed}/{len(futures)}")

    records.sort(key=lambda record: record["recess_expenses"], reverse=True)
    return {
        "source": "camara_dados_abertos_and_constitution_art_57",
        "source_url": RECESS_SOURCE_URL,
        "generated_at": datetime.now(UTC).isoformat(),
        "year": year,
        "periods": periods,
        "count": len(records),
        "methodology": {
            "recess_rule": (
                "Art. 57: Congresso Nacional reúne-se de 2/2 a 17/7 e de 1/8 a 22/12; "
                "este ETL trata os intervalos restantes do ano analisado como recesso."
            ),
            "activity": (
                "Atividade em recesso usa eventos e discursos registrados pela API da Câmara."
            ),
            "spending": "Gasto em recesso usa dataDocumento das despesas CEAP.",
            "correlation": (
                "Correlação operacional: gasto em recesso por atividade registrada e por ponto "
                "do índice geral de produtividade."
            ),
        },
        "summary": build_summary(records),
        "records": records,
    }


def build_summary(records: list[dict]) -> dict:
    total_recess_expenses = sum(float(record["recess_expenses"]) for record in records)
    flagged = [
        record
        for record in records
        if record["recess_signal"] == "spending_without_recorded_activity"
    ]
    return {
        "total_recess_expenses": round(total_recess_expenses, 2),
        "deputies_with_recess_spending": sum(
            1 for record in records if record["recess_expenses"] > 0
        ),
        "deputies_with_recess_activity": sum(
            1 for record in records if record["recess_activity_count"] > 0
        ),
        "spending_without_recorded_activity_count": len(flagged),
    }


def build_spending_only_payload(
    deputies: list[dict],
    expenses: list[dict],
    year: int,
    analysis_end_date: str | None = None,
) -> dict:
    """Recesso só com gastos (sem correlação de atividade).

    Para cargos sem um endpoint de eventos/discursos equivalente ao da Câmara (ex.:
    Senado): mede o gasto da cota durante o recesso constitucional, sem o cruzamento
    com atividade registrada. Reusa `build_recess_periods`/`sum_recess_expenses`
    (mesma regra do Art. 57) — só não faz chamadas de rede por deputado.
    """
    periods = build_recess_periods(year, analysis_end_date)
    expenses_by_deputy = sum_recess_expenses(expenses, periods)
    records = []
    for deputy in deputies:
        deputy_id = int(deputy["id"])
        summary = expenses_by_deputy.get(
            deputy_id,
            {
                "recess_expenses": 0.0,
                "non_recess_expenses": 0.0,
                "recess_expense_share": 0,
                "recess_document_count": 0,
                "non_recess_document_count": 0,
            },
        )
        recess_expenses = float(summary.get("recess_expenses", 0))
        records.append(
            {
                "deputy_id": deputy_id,
                "name": deputy.get("name"),
                "party": deputy.get("party"),
                "state": deputy.get("state"),
                "year": year,
                **summary,
                "recess_event_count": 0,
                "recess_speech_count": 0,
                "recess_activity_count": 0,
                "productivity_index": None,
                "recess_spend_per_activity": None,
                "recess_spend_per_productivity_point": None,
                "recess_signal": (
                    "no_recess_spending"
                    if recess_expenses <= 0
                    else "spending_activity_unavailable"
                ),
            }
        )

    records.sort(key=lambda record: record["recess_expenses"], reverse=True)
    return {
        "source": "senado_ceaps_and_constitution_art_57",
        "source_url": RECESS_SOURCE_URL,
        "generated_at": datetime.now(UTC).isoformat(),
        "year": year,
        "periods": periods,
        "count": len(records),
        "methodology": {
            "recess_rule": (
                "Art. 57: Congresso Nacional reúne-se de 2/2 a 17/7 e de 1/8 a 22/12; "
                "este ETL trata os intervalos restantes do ano analisado como recesso."
            ),
            "spending": "Gasto em recesso usa a data (DATA) dos lançamentos do CEAPS.",
            "activity": (
                "Sem correlação de atividade: a API do Senado não expõe um equivalente a "
                "eventos/discursos por data para o mandato atual — só o gasto é medido."
            ),
        },
        "summary": build_summary(records),
        "records": records,
    }


def build_error_record(deputy: dict, year: int, error: Exception) -> dict:
    return {
        "deputy_id": int(deputy["id"]),
        "name": deputy.get("name"),
        "party": deputy.get("party"),
        "state": deputy.get("state"),
        "year": year,
        "recess_expenses": 0,
        "non_recess_expenses": 0,
        "recess_expense_share": 0,
        "recess_document_count": 0,
        "non_recess_document_count": 0,
        "recess_event_count": 0,
        "recess_speech_count": 0,
        "recess_activity_count": 0,
        "productivity_index": None,
        "recess_spend_per_activity": None,
        "recess_spend_per_productivity_point": None,
        "recess_signal": "error_collecting_recess_activity",
        "collection_error": str(error),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analyze recess spending and activity.")
    parser.add_argument(
        "--deputies",
        default="data/deputies_enriched.json",
        help="Input enriched deputies JSON.",
    )
    parser.add_argument("--expenses", default="data/expenses.json", help="Input expenses JSON.")
    parser.add_argument(
        "--performance",
        default="data/performance.json",
        help="Input performance JSON.",
    )
    parser.add_argument(
        "--output",
        default="data/recess_analysis.json",
        help="Output recess analysis JSON.",
    )
    parser.add_argument("--year", type=int, default=date.today().year, help="Reference year.")
    parser.add_argument("--analysis-end-date", default=None, help="Limit analysis to YYYY-MM-DD.")
    parser.add_argument("--base-url", default=CAMARA_BASE_URL, help="Câmara API base URL.")
    parser.add_argument("--limit", type=int, default=None, help="Optional deputy limit.")
    parser.add_argument("--workers", type=int, default=4, help="Concurrent API workers.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    client = CamaraClient(base_url=args.base_url, config=HttpConfig())
    deputies_payload = read_json(Path(args.deputies))
    expenses_payload = read_json(Path(args.expenses))
    performance_payload = read_json(Path(args.performance))
    payload = build_payload(
        client,
        deputies_payload["deputies"],
        expenses_payload["expenses"],
        performance_payload["records"],
        year=args.year,
        analysis_end_date=args.analysis_end_date,
        limit=args.limit,
        workers=args.workers,
    )
    write_json(Path(args.output), payload)
    print(f"Wrote recess analysis for {payload['count']} deputies to {args.output}")


if __name__ == "__main__":
    main()
