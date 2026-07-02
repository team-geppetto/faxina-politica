from __future__ import annotations

import argparse
import re
import unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from poligrafo_politico.camara import CAMARA_BASE_URL, CamaraClient, HttpConfig
from poligrafo_politico.io import read_json, write_json

_TOKEN_SPLIT = re.compile(r"[\s/,;()\-.]+")


def canonical_party(value: str | None) -> str:
    text = unicodedata.normalize("NFKD", str(value or ""))
    text = "".join(character for character in text if not unicodedata.combining(character))
    return text.strip().upper()


def build_orientation_lookup(orientations: list[dict], known_parties: set[str]) -> dict[str, str]:
    """Map each party to its binding orientation, expanding bloc/federation labels.

    A label like "PT, PCdoB, PV" or "Federação Brasil da Esperança (PT/PCdoB/PV)"
    binds each member party, so we tokenise it and keep only tokens that are real
    party acronyms (present in the deputies set), ignoring connective words.
    """
    lookup: dict[str, str] = {}
    for orientation in orientations:
        bloc = orientation.get("party_bloc")
        value = orientation.get("orientation")
        if not bloc or not value:
            continue
        canon = canonical_party(bloc)
        lookup.setdefault(canon, value)
        for token in _TOKEN_SPLIT.split(canon):
            if token in known_parties:
                lookup[token] = value
    return lookup

# Orientation values that mean the party did not bind its members to a position.
UNBOUND_ORIENTATIONS = {"liberado", "liberada", "obstrução liberada", ""}
# Minimum number of nominal votings a deputy must be eligible for before the
# inefficiency/incoherence pillars are scored, to avoid penalising tiny samples.
MIN_VOTES_FOR_SCORING = 10
# The Câmara /votacoes endpoint rejects wide date intervals (HTTP 400); a ~1 month
# span is accepted, so we sweep the period in short windows and merge.
MAX_WINDOW_DAYS = 28
# Roll-call (nominal) votes happen in plenary; restricting to it both matches the
# PRD scope ("sessões deliberativas de Plenário") and avoids fetching individual
# votes for thousands of procedural/committee votings that carry none.
PLENARY_BODY = "PLEN"


def is_plenary(voting: dict) -> bool:
    return str(voting.get("body") or "").strip().upper() == PLENARY_BODY


def date_windows(
    start_date: str,
    end_date: str,
    window_days: int = MAX_WINDOW_DAYS,
) -> list[tuple[str, str]]:
    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)
    windows: list[tuple[str, str]] = []
    cursor = start
    while cursor <= end:
        window_end = min(cursor + timedelta(days=window_days - 1), end)
        windows.append((cursor.isoformat(), window_end.isoformat()))
        cursor = window_end + timedelta(days=1)
    return windows


def fetch_votings_in_windows(
    client: CamaraClient,
    start_date: str,
    end_date: str,
) -> list[dict]:
    """Fetch votings across the whole period, one accepted window at a time."""
    seen: set = set()
    votings: list[dict] = []
    for window_start, window_end in date_windows(start_date, end_date):
        for voting in client.fetch_votings(window_start, window_end):
            voting_id = voting.get("id")
            if voting_id in seen:
                continue
            seen.add(voting_id)
            votings.append(voting)
    return votings


def normalize_vote_type(value: str | None) -> str:
    return str(value or "").strip().lower()


def votes_disagree(vote_type: str | None, orientation: str | None) -> bool:
    """True when a cast vote diverges from a binding party orientation."""
    vote = normalize_vote_type(vote_type)
    target = normalize_vote_type(orientation)
    if not vote or not target or target in UNBOUND_ORIENTATIONS:
        return False
    return vote != target


def select_nominal_votings(voting_details: list[dict]) -> list[dict]:
    """Keep only votings that actually recorded individual (nominal) votes."""
    return [detail for detail in voting_details if detail.get("votes")]


def build_individual_vote_records(deputies: list[dict], voting_details: list[dict]) -> list[dict]:
    """Histórico de votação nominal por deputado: data, descrição, o voto e o resultado.

    Marca "Ausente" quando o deputado não registrou voto numa votação nominal em que a
    Casa deliberou — o objetivo não é só mostrar o que ele votou, mas se votou.
    """
    nominal = select_nominal_votings(voting_details)
    deputy_ids = [int(deputy["id"]) for deputy in deputies]
    votes_by_deputy: dict[int, list[dict]] = {deputy_id: [] for deputy_id in deputy_ids}

    for detail in nominal:
        voting = detail.get("voting", {}) or {}
        approved = voting.get("approved")
        result = "Aprovada" if approved == 1 else "Rejeitada" if approved == 0 else None
        entry_base = {
            "date": voting.get("date"),
            "description": voting.get("description"),
            "matter": voting.get("proposition_description"),
            "result": result,
        }
        vote_by_deputy = {
            int(vote["deputy_id"]): vote
            for vote in detail.get("votes", [])
            if vote.get("deputy_id") is not None
        }
        for deputy_id in deputy_ids:
            vote = vote_by_deputy.get(deputy_id)
            votes_by_deputy[deputy_id].append(
                {**entry_base, "vote": vote["vote_type"] if vote else "Ausente"}
            )

    records: list[dict] = []
    for deputy_id, votes in votes_by_deputy.items():
        votes.sort(key=lambda item: item.get("date") or "", reverse=True)
        records.append({"deputy_id": deputy_id, "votes": votes})
    return records


def write_deputy_vote_files(records: list[dict], output_dir: str | Path) -> int:
    """Escreve um arquivo por parlamentar com o histórico de votação nominal.

    Carregado sob demanda pelo frontend, no mesmo padrão de
    `legislative.write_proposition_files` (evita inflar o database.json).
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for record in records:
        votes = record.get("votes", [])
        write_json(
            output_dir / f"{record['deputy_id']}.json",
            {"deputy_id": record["deputy_id"], "count": len(votes), "votes": votes},
        )
    return len(records)


def aggregate_deputy_voting(deputies: list[dict], voting_details: list[dict]) -> list[dict]:
    nominal = select_nominal_votings(voting_details)
    nominal_count = len(nominal)

    tallies: dict[int, dict] = {
        int(deputy["id"]): {
            "deputy_id": int(deputy["id"]),
            "name": deputy.get("name"),
            "party": deputy.get("party"),
            "state": deputy.get("state"),
            "votes_cast": 0,
            "votes_with_party_orientation": 0,
            "party_divergences": 0,
        }
        for deputy in deputies
    }
    known_parties = {canonical_party(deputy.get("party")) for deputy in deputies}
    known_parties.discard("")

    for detail in nominal:
        orientation_by_party = build_orientation_lookup(
            detail.get("orientations", []), known_parties
        )
        for vote in detail.get("votes", []):
            deputy_id = vote.get("deputy_id")
            if deputy_id is None:
                continue
            tally = tallies.get(int(deputy_id))
            if tally is None:
                continue
            tally["votes_cast"] += 1
            orientation = orientation_by_party.get(canonical_party(vote.get("party")))
            if orientation and normalize_vote_type(orientation) not in UNBOUND_ORIENTATIONS:
                tally["votes_with_party_orientation"] += 1
                if votes_disagree(vote.get("vote_type"), orientation):
                    tally["party_divergences"] += 1

    return [finalize_tally(tally, nominal_count) for tally in tallies.values()]


def finalize_tally(tally: dict, nominal_count: int) -> dict:
    votes_cast = tally["votes_cast"]
    absences = max(0, nominal_count - votes_cast)
    with_orientation = tally["votes_with_party_orientation"]
    divergences = tally["party_divergences"]

    tally["nominal_voting_count"] = nominal_count
    tally["absences"] = absences
    tally["participation_rate"] = round(votes_cast / nominal_count, 4) if nominal_count else None
    tally["absence_rate"] = round(absences / nominal_count, 4) if nominal_count else None
    tally["party_divergence_rate"] = (
        round(divergences / with_orientation, 4) if with_orientation else None
    )
    tally["has_sufficient_sample"] = nominal_count >= MIN_VOTES_FOR_SCORING
    return tally


def collect_voting_details(
    client: CamaraClient,
    votings: list[dict],
    workers: int = 4,
    cache_dir: str | None = None,
) -> list[dict]:
    cache_path = Path(cache_dir) if cache_dir else None
    if cache_path:
        cache_path.mkdir(parents=True, exist_ok=True)

    def cache_file(voting_id: str) -> Path | None:
        if not cache_path:
            return None
        safe = re.sub(r"[^A-Za-z0-9_-]", "_", str(voting_id))
        return cache_path / f"voting_{safe}.json"

    def fetch_detail(voting: dict) -> dict:
        voting_id = voting["id"]
        path = cache_file(voting_id)
        if path and path.exists():
            cached = read_json(path)
            return {
                "voting": voting,
                "votes": cached.get("votes", []),
                "orientations": cached.get("orientations", []),
            }
        votes = client.fetch_voting_votes(voting_id)
        orientations = client.fetch_voting_orientations(voting_id)
        if path:
            write_json(path, {"votes": votes, "orientations": orientations})
        return {"voting": voting, "votes": votes, "orientations": orientations}

    details: list[dict] = []
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {executor.submit(fetch_detail, voting): voting for voting in votings}
        for completed, future in enumerate(as_completed(futures), start=1):
            try:
                details.append(future.result())
            except Exception:  # noqa: BLE001 - a single failed voting must not abort the run
                details.append({"voting": futures[future], "votes": [], "orientations": []})
            if completed % 25 == 0 or completed == len(futures):
                print(f"Voting detail progress: {completed}/{len(futures)}")

    return details


def build_payload(
    client: CamaraClient,
    deputies: list[dict],
    start_date: str,
    end_date: str,
    limit: int | None = None,
    workers: int = 4,
    cache_dir: str | None = None,
    votes_output_dir: str | Path | None = None,
) -> dict:
    all_votings = fetch_votings_in_windows(client, start_date, end_date)
    votings = [voting for voting in all_votings if is_plenary(voting)]
    print(f"Votings: {len(all_votings)} total, {len(votings)} no plenário")
    if limit:
        votings = votings[:limit]
    voting_details = collect_voting_details(client, votings, workers=workers, cache_dir=cache_dir)
    if votes_output_dir:
        individual_records = build_individual_vote_records(deputies, voting_details)
        written = write_deputy_vote_files(individual_records, votes_output_dir)
        print(f"Individual vote histories: {written} deputados -> {votes_output_dir}")
    records = aggregate_deputy_voting(deputies, voting_details)
    nominal_voting_count = len(select_nominal_votings(voting_details))

    return {
        "source": "camara_dados_abertos",
        "generated_at": datetime.now(UTC).isoformat(),
        "period": {"start_date": start_date, "end_date": end_date},
        "count": len(records),
        "summary": {
            "total_voting_count": len(all_votings),
            "plenary_voting_count": len(votings),
            "voting_count": len(voting_details),
            "nominal_voting_count": nominal_voting_count,
            "min_votes_for_scoring": MIN_VOTES_FOR_SCORING,
        },
        "methodology": {
            "absence_rate": (
                "Proporção de votações nominais do período em que o deputado não "
                "registrou voto (proxy de ausências em deliberações de plenário)."
            ),
            "party_divergence_rate": (
                "Proporção dos votos do deputado que divergiram da orientação oficial "
                "do partido/bloco, considerando apenas votações com orientação vinculante."
            ),
            "min_votes_for_scoring": (
                "Pilares de ineficiência/incoerência só pontuam com amostra mínima de "
                f"{MIN_VOTES_FOR_SCORING} votações nominais."
            ),
        },
        "records": records,
    }


def parse_args() -> argparse.Namespace:
    today = date.today()
    parser = argparse.ArgumentParser(description="Build deputy nominal-voting metrics.")
    parser.add_argument(
        "--deputies",
        default="data/deputies_enriched.json",
        help="Input enriched deputies JSON.",
    )
    parser.add_argument(
        "--output",
        default="data/voting_analysis.json",
        help="Output JSON path.",
    )
    parser.add_argument(
        "--start-date",
        default=f"{today.year}-01-01",
        help="Start date YYYY-MM-DD.",
    )
    parser.add_argument("--end-date", default=today.isoformat(), help="End date YYYY-MM-DD.")
    parser.add_argument("--base-url", default=CAMARA_BASE_URL, help="Câmara API base URL.")
    parser.add_argument("--limit", type=int, default=None, help="Optional voting limit.")
    parser.add_argument("--workers", type=int, default=4, help="Concurrent API workers.")
    parser.add_argument(
        "--cache-dir",
        default=None,
        help="Optional dir to cache per-voting votes/orientations for fast reruns.",
    )
    parser.add_argument(
        "--votes-dir",
        default="data/votes",
        help="Diretório do histórico de votação nominal por deputado (um arquivo por id).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    deputies_payload = read_json(Path(args.deputies))
    # Higher timeout/retries: this stage makes thousands of calls and the
    # /votacoes endpoint is occasionally slow.
    client = CamaraClient(
        base_url=args.base_url,
        config=HttpConfig(timeout_seconds=60.0, max_retries=5),
    )
    payload = build_payload(
        client,
        deputies_payload["deputies"],
        start_date=args.start_date,
        end_date=args.end_date,
        limit=args.limit,
        workers=args.workers,
        cache_dir=args.cache_dir,
        votes_output_dir=args.votes_dir,
    )
    write_json(Path(args.output), payload)
    print(f"Wrote voting analysis for {payload['count']} deputies to {args.output}")


if __name__ == "__main__":
    main()
