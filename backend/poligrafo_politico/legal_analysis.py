from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

from poligrafo_politico.io import read_json, write_json
from poligrafo_politico.tse import (
    FEDERAL_DEPUTY_POSITION_CODE,
    TSE_OPEN_DATA_URL,
    download_consulta_cand,
    load_candidates,
    normalize_name,
)

MAX_LEGAL_PENALTY = 400

# Map a normalized status keyword to (points, human-readable finding label). Each
# matched finding contributes its points; the pillar is capped at MAX_LEGAL_PENALTY.
JUDICIAL_FINDINGS: tuple[tuple[str, int, str], ...] = (
    ("cassado", 400, "Registro de candidatura cassado"),
    ("inelegivel", 400, "Declarado inelegível"),
    ("indeferido", 300, "Candidatura indeferida (Ficha Limpa / inelegibilidade)"),
    ("nao conhecimento", 150, "Registro não conhecido"),
    ("contas rejeitadas", 150, "Contas de campanha rejeitadas"),
    ("renuncia", 100, "Renúncia ao registro de candidatura"),
    # consulta_cand (2022+) traz só APTO/INAPTO, sem o motivo detalhado.
    ("inapto", 150, "Candidatura inapta no TSE (motivo não detalhado em consulta_cand)"),
)


def build_findings(candidate: dict) -> list[dict]:
    """Derive scored legal findings from a normalized TSE candidate record."""
    haystack = " ".join(
        normalize_name(candidate.get(field)).lower()
        for field in ("candidacy_status", "judgment_status")
        if candidate.get(field)
    )
    findings: list[dict] = []
    seen: set[str] = set()
    for keyword, points, label in JUDICIAL_FINDINGS:
        if keyword in haystack and label not in seen:
            findings.append({"type": label, "points": points, "keyword": keyword})
            seen.add(label)
    return findings


def calculate_legal_penalty(findings: list[dict]) -> int:
    return min(MAX_LEGAL_PENALTY, sum(finding["points"] for finding in findings))


def index_candidates(candidates: list[dict]) -> dict[tuple[str, str], list[dict]]:
    index: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for candidate in candidates:
        name = candidate.get("normalized_name", "")
        if name:
            index[(name, candidate.get("state", ""))].append(candidate)
    return index


def match_candidate(
    deputy: dict,
    index: dict[tuple[str, str], list[dict]],
) -> tuple[dict | None, str]:
    """Match by normalized civil name + UF; disambiguate collisions by birth date."""
    key = (
        normalize_name(deputy.get("civil_name") or deputy.get("name")),
        deputy.get("state", ""),
    )
    matches = index.get(key, [])
    if not matches:
        return None, "unmatched"
    if len(matches) == 1:
        return matches[0], "matched"

    birth_date = (deputy.get("birth_date") or "").strip()
    if birth_date:
        for candidate in matches:
            if candidate.get("birth_date") == birth_date:
                return candidate, "matched"
    # Homonyms in the same UF that birth date cannot separate: do not guess.
    return None, "ambiguous"


def build_legal_records(deputies: list[dict], candidates: list[dict]) -> list[dict]:
    index = index_candidates(candidates)
    records: list[dict] = []

    for deputy in deputies:
        candidate, status = match_candidate(deputy, index)
        record = {
            "deputy_id": int(deputy["id"]),
            "name": deputy.get("name"),
            "party": deputy.get("party"),
            "state": deputy.get("state"),
            "matched": candidate is not None,
            "match_status": status,
            "legal_penalty": 0,
            "findings": [],
        }
        if candidate is not None:
            findings = build_findings(candidate)
            record["tse_candidate"] = {
                "sq_candidate": candidate.get("sq_candidate"),
                "ballot_name": candidate.get("ballot_name"),
                "candidacy_status": candidate.get("candidacy_status"),
                "judgment_status": candidate.get("judgment_status"),
            }
            record["legal_penalty"] = calculate_legal_penalty(findings)
            record["findings"] = findings
        records.append(record)

    return records


def build_skipped_payload(reason: str, deputy_count: int) -> dict:
    return {
        "source": "tse_consulta_cand",
        "generated_at": datetime.now(UTC).isoformat(),
        "status": "skipped",
        "reason": reason,
        "deputy_count": deputy_count,
        "matched_count": 0,
        "count": 0,
        "records": [],
    }


def build_payload(
    deputies: list[dict],
    candidates: list[dict],
    year: int,
    source: str | None = None,
) -> dict:
    records = build_legal_records(deputies, candidates)
    matched = sum(1 for record in records if record["matched"])
    ambiguous = sum(1 for record in records if record["match_status"] == "ambiguous")
    penalized = sum(1 for record in records if record["legal_penalty"] > 0)
    findings_by_type: dict[str, int] = defaultdict(int)
    for record in records:
        for finding in record["findings"]:
            findings_by_type[finding["type"]] += 1

    return {
        "source": "tse_consulta_cand",
        "source_url": TSE_OPEN_DATA_URL,
        "source_file": source,
        "generated_at": datetime.now(UTC).isoformat(),
        "status": "ok",
        "year": year,
        "deputy_count": len(deputies),
        "candidate_count": len(candidates),
        "matched_count": matched,
        "ambiguous_count": ambiguous,
        "penalized_count": penalized,
        "count": len(records),
        "max_legal_penalty": MAX_LEGAL_PENALTY,
        "methodology": {
            "matching": (
                "Casamento por nome civil normalizado (sem acentos, maiúsculas) + UF "
                "contra a base oficial consulta_cand do TSE; colisões de homônimos "
                "na mesma UF são desempatadas pela data de nascimento."
            ),
            "findings": {label: points for _, points, label in JUDICIAL_FINDINGS},
            "caveat": (
                "Candidaturas de 2026 só ficam disponíveis após o registro (agosto/2026); "
                "use uma eleição de referência anterior (ex.: 2022) até lá."
            ),
        },
        "findings_summary": dict(findings_by_type),
        "records": records,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build TSE/Ficha Limpa legal analysis.")
    parser.add_argument(
        "--deputies",
        default="data/deputies_enriched.json",
        help="Input enriched deputies JSON.",
    )
    parser.add_argument("--output", default="data/legal_analysis.json", help="Output JSON path.")
    parser.add_argument(
        "--csv",
        default=None,
        help=(
            "Path to a TSE consulta_cand CSV file, a directory of them, or a glob. "
            "When omitted (and without --download), the legal pillar is skipped."
        ),
    )
    parser.add_argument(
        "--download",
        action="store_true",
        help="Download+extract consulta_cand_<year> from the TSE CDN into --download-dir.",
    )
    parser.add_argument(
        "--download-dir",
        default="data/tse",
        help="Where to store/read the downloaded consulta_cand CSVs.",
    )
    parser.add_argument(
        "--year",
        type=int,
        default=None,
        help="TSE election year (e.g. 2022); required with --download.",
    )
    parser.add_argument(
        "--position-code",
        type=int,
        default=FEDERAL_DEPUTY_POSITION_CODE,
        help="TSE CD_CARGO to filter (6 = Deputado Federal).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    deputies_payload = read_json(Path(args.deputies))
    deputies = deputies_payload["deputies"]

    source = args.csv
    if not source and args.download:
        if not args.year:
            raise SystemExit("--download requires --year")
        source = str(download_consulta_cand(args.year, args.download_dir))

    if not source:
        payload = build_skipped_payload(
            reason="missing --csv/--download (no TSE consulta_cand configured)",
            deputy_count=len(deputies),
        )
        write_json(Path(args.output), payload)
        print(f"Skipped legal analysis: {payload['reason']}")
        return

    candidates = load_candidates(source, position_code=args.position_code)
    payload = build_payload(deputies, candidates, year=args.year, source=source)
    write_json(Path(args.output), payload)
    print(
        f"Wrote legal analysis: {payload['matched_count']}/{payload['count']} deputados "
        f"casados, {payload['penalized_count']} penalizados -> {args.output}"
    )


if __name__ == "__main__":
    main()
