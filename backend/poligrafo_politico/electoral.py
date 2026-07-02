"""Camada eleitoral (FEAT-04 Fase 2): candidatos por cargo/UF a partir do TSE.

Diferente do pilar jurídico (`legal_analysis.py`, que cruza os 513 deputados em exercício),
esta camada expõe **todos os candidatos** de uma eleição de referência, agrupados por cargo e
UF, carregando junto o sinal **factual** de elegibilidade (APTO/INAPTO). É informativo e **fora
do score** — coerente com a ética do projeto (mostra o fato, não rotula mérito).

Os artefatos são fatiados (`data/electoral/<ano>/<cargo>/<UF>.json`) + um índice pequeno
(`index.json`), seguindo o padrão das proposições (`legislative.write_proposition_files`): o
frontend lê o índice de cara e baixa cada shard sob demanda, sem inflar o `database.json`.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

from poligrafo_politico.io import write_json
from poligrafo_politico.tse import (
    ELECTORAL_POSITIONS,
    NATIONAL_UF,
    TSE_OPEN_DATA_URL,
    download_consulta_cand,
    load_all_candidates,
)

# Campos enxutos que vão para cada shard (o cargo/UF já estão no caminho do arquivo).
SHARD_FIELDS = (
    "sq_candidate",
    "name",
    "ballot_name",
    "party",
    "state",
    "candidacy_status",
    "election_result",
)


def is_apto(candidate: dict) -> bool:
    return str(candidate.get("candidacy_status") or "").strip().upper() == "APTO"


def is_elected(candidate: dict) -> bool:
    # DS_SIT_TOT_TURNO: ELEITO / ELEITO POR QP / ELEITO POR MÉDIA (≠ "NÃO ELEITO").
    return str(candidate.get("election_result") or "").strip().upper().startswith("ELEITO")


def shard_uf(candidate: dict) -> str:
    """UF do shard — Presidente é nacional (sem UF) e cai sob NATIONAL_UF."""
    if candidate.get("position_slug") == ELECTORAL_POSITIONS[1][0]:
        return NATIONAL_UF
    return str(candidate.get("state") or "").strip().upper() or NATIONAL_UF


def build_shards(candidates: list[dict]) -> dict[tuple[str, str], list[dict]]:
    """Agrupa os candidatos por (cargo-slug, UF) com apenas os campos de exibição."""
    shards: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for candidate in candidates:
        slug = candidate.get("position_slug")
        if not slug:
            continue
        record = {field: candidate.get(field) for field in SHARD_FIELDS}
        shards[(slug, shard_uf(candidate))].append(record)
    for records in shards.values():
        records.sort(
            key=lambda item: (str(item.get("name") or ""), str(item.get("sq_candidate") or ""))
        )
    return dict(shards)


def _counts(candidates: list[dict]) -> dict[str, int]:
    apto = sum(1 for candidate in candidates if is_apto(candidate))
    elected = sum(1 for candidate in candidates if is_elected(candidate))
    return {
        "total": len(candidates),
        "apto": apto,
        "inapto": len(candidates) - apto,
        "elected": elected,
    }


def build_index(candidates: list[dict], year: int, source: str | None = None) -> dict:
    """Índice por cargo/UF (contagens + elegibilidade) lido de cara pelo seletor do frontend."""
    by_position: dict[int, list[dict]] = defaultdict(list)
    for candidate in candidates:
        code = candidate.get("position_code")
        if code in ELECTORAL_POSITIONS:
            by_position[code].append(candidate)

    positions: list[dict] = []
    for code in sorted(by_position):
        slug, label = ELECTORAL_POSITIONS[code]
        group = by_position[code]
        by_uf: dict[str, list[dict]] = defaultdict(list)
        for candidate in group:
            by_uf[shard_uf(candidate)].append(candidate)
        states = [{"uf": uf, **_counts(by_uf[uf])} for uf in sorted(by_uf)]
        positions.append(
            {"code": code, "slug": slug, "label": label, **_counts(group), "states": states}
        )

    totals = _counts(candidates)
    return {
        "source": "tse_consulta_cand",
        "source_url": TSE_OPEN_DATA_URL,
        "source_file": source,
        "generated_at": datetime.now(UTC).isoformat(),
        "status": "ok",
        "year": year,
        "candidate_count": totals["total"],
        "apto_count": totals["apto"],
        "inapto_count": totals["inapto"],
        "positions": positions,
        "methodology": {
            "scope": (
                "Camada eleitoral: todos os candidatos titulares (exclui vice/suplente) da eleição "
                f"de referência {year}, por cargo e UF. Fonte oficial consulta_cand do TSE."
            ),
            "eligibility": (
                "APTO/INAPTO é a situação da candidatura no TSE — um FATO factual, exibido sem "
                "rótulo de mérito e FORA do score."
            ),
            "caveat": (
                "Candidaturas de 2026 só ficam disponíveis após o registro (agosto/2026); "
                f"até lá usa-se uma eleição de referência anterior ({year})."
            ),
        },
    }


def build_skipped_index(reason: str) -> dict:
    return {
        "source": "tse_consulta_cand",
        "generated_at": datetime.now(UTC).isoformat(),
        "status": "skipped",
        "reason": reason,
        "candidate_count": 0,
        "apto_count": 0,
        "inapto_count": 0,
        "positions": [],
    }


def write_electoral_files(
    index: dict, shards: dict[tuple[str, str], list[dict]], out_dir: str | Path
) -> int:
    """Grava `index.json` + um arquivo por (cargo, UF). Retorna o nº de shards escritos."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_json(out_dir / "index.json", index)
    for (slug, uf), records in shards.items():
        write_json(
            out_dir / slug / f"{uf}.json",
            {"position": slug, "uf": uf, "count": len(records), "candidates": records},
        )
    return len(shards)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build the TSE electoral layer (candidates by position/UF)."
    )
    parser.add_argument("--output-dir", default="data/electoral", help="Base output directory.")
    parser.add_argument(
        "--csv",
        default=None,
        help="Path to a TSE consulta_cand CSV file, a directory of them, or a glob.",
    )
    parser.add_argument(
        "--download",
        action="store_true",
        help="Download consulta_cand_<year> from the TSE CDN.",
    )
    parser.add_argument(
        "--download-dir", default="data/tse", help="Where to store/read downloaded CSVs."
    )
    parser.add_argument("--year", type=int, default=None, help="TSE election year (e.g. 2022).")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_base = Path(args.output_dir) / str(args.year or "unknown")

    source = args.csv
    if not source and args.download:
        if not args.year:
            raise SystemExit("--download requires --year")
        source = str(download_consulta_cand(args.year, args.download_dir))

    if not source:
        skipped = build_skipped_index("missing --csv/--download (no TSE consulta_cand)")
        write_json(out_base / "index.json", skipped)
        print("Skipped electoral layer: no TSE consulta_cand configured")
        return

    candidates = load_all_candidates(source)
    index = build_index(candidates, year=args.year, source=source)
    shards = build_shards(candidates)
    written = write_electoral_files(index, shards, out_base)
    print(
        f"Wrote electoral layer: {index['candidate_count']} candidatos "
        f"({index['inapto_count']} INAPTO) em {written} shards -> {out_base}"
    )


if __name__ == "__main__":
    main()
