from __future__ import annotations

import json
from pathlib import Path

from poligrafo_politico.electoral import (
    build_index,
    build_shards,
    is_apto,
    is_elected,
    write_electoral_files,
)
from poligrafo_politico.tse import load_all_candidates, normalize_candidate

CSV_HEADER = (
    "CD_CARGO;DS_CARGO;NM_CANDIDATO;NM_URNA_CANDIDATO;SG_UF;SG_PARTIDO;NR_CPF_CANDIDATO;"
    "DT_NASCIMENTO;SQ_CANDIDATO;DS_SITUACAO_CANDIDATURA;DS_SIT_TOT_TURNO"
)


def _row(
    cargo: str,
    ds_cargo: str,
    name: str,
    uf: str,
    sq: str,
    situ: str = "APTO",
    sittot: str = "ELEITO",
    party: str = "ABC",
) -> str:
    return (
        f"{cargo};{ds_cargo};{name};{name};{uf};{party};000;01/02/1970;{sq};{situ};{sittot}"
    )


def _cand(
    cargo: str, name: str, uf: str, sq: str, situ: str = "APTO", sittot: str = "ELEITO"
) -> dict:
    return normalize_candidate(
        {
            "CD_CARGO": cargo,
            "DS_CARGO": "X",
            "NM_CANDIDATO": name,
            "NM_URNA_CANDIDATO": name,
            "SG_UF": uf,
            "SG_PARTIDO": "ABC",
            "SQ_CANDIDATO": sq,
            "DS_SITUACAO_CANDIDATURA": situ,
            "DS_SIT_TOT_TURNO": sittot,
        }
    )


def _write_csv(path: Path, rows: list[str]) -> None:
    path.write_text("\n".join([CSV_HEADER, *rows]) + "\n", encoding="latin-1")


def test_normalize_candidate_maps_position_fields() -> None:
    candidate = _cand("6", "FULANO", "SP", "1")
    assert candidate["position_code"] == 6
    assert candidate["position_slug"] == "deputado-federal"


def test_load_all_candidates_filters_positions_and_dedupes(tmp_path: Path) -> None:
    csv_path = tmp_path / "consulta_cand_2022_SP.csv"
    _write_csv(
        csv_path,
        [
            _row("1", "PRESIDENTE", "PRES A", "BR", "10"),
            _row("2", "VICE-PRESIDENTE", "VICE A", "BR", "11"),  # vice → ignorado
            _row("5", "SENADOR", "SEN A", "SP", "20"),
            _row("6", "DEPUTADO FEDERAL", "DEP F A", "SP", "30"),
            _row("6", "DEPUTADO FEDERAL", "DEP F A", "SP", "30"),  # duplicado por SQ
            _row("7", "DEPUTADO ESTADUAL", "DEP E A", "SP", "40"),
            _row("9", "1º SUPLENTE", "SUP A", "SP", "50"),  # suplente → ignorado
        ],
    )
    candidates = load_all_candidates(str(csv_path))
    slugs = sorted(c["position_slug"] for c in candidates)
    assert slugs == ["deputado-estadual", "deputado-federal", "presidente", "senador"]
    assert len(candidates) == 4  # vice/suplente fora, duplicata removida


def test_build_index_counts_eligibility_per_position_and_uf() -> None:
    candidates = [
        _cand("6", "A", "SP", "1", situ="APTO"),
        _cand("6", "B", "SP", "2", situ="INAPTO", sittot="NÃO ELEITO"),
        _cand("6", "C", "RJ", "3", situ="APTO"),
        _cand("1", "PRES", "SP", "4", situ="APTO"),  # presidente → BR
    ]
    index = build_index(candidates, year=2022)
    assert index["candidate_count"] == 4
    assert index["apto_count"] == 3
    assert index["inapto_count"] == 1

    by_slug = {p["slug"]: p for p in index["positions"]}
    dep_federal = by_slug["deputado-federal"]
    assert dep_federal["total"] == 3
    assert dep_federal["inapto"] == 1
    states = {s["uf"]: s for s in dep_federal["states"]}
    assert states["SP"]["total"] == 2 and states["SP"]["inapto"] == 1
    assert states["RJ"]["total"] == 1
    # Presidente é nacional → agrupado sob BR.
    assert by_slug["presidente"]["states"][0]["uf"] == "BR"


def test_build_shards_groups_trimmed_records_with_president_under_br() -> None:
    candidates = [
        _cand("1", "PRES", "SP", "1"),
        _cand("6", "ZEDA", "SP", "2"),
        _cand("6", "ANA", "SP", "3"),
    ]
    shards = build_shards(candidates)
    assert ("presidente", "BR") in shards
    assert ("deputado-federal", "SP") in shards
    sp = shards[("deputado-federal", "SP")]
    assert [c["name"] for c in sp] == ["ANA", "ZEDA"]  # ordenado por nome
    assert set(sp[0]) == {
        "sq_candidate",
        "name",
        "ballot_name",
        "party",
        "state",
        "candidacy_status",
        "election_result",
    }


def test_eligibility_and_elected_helpers() -> None:
    assert is_apto(_cand("6", "A", "SP", "1", situ="APTO"))
    assert not is_apto(_cand("6", "A", "SP", "1", situ="INAPTO"))
    assert is_elected(_cand("6", "A", "SP", "1", sittot="ELEITO POR QP"))
    assert not is_elected(_cand("6", "A", "SP", "1", sittot="NÃO ELEITO"))
    assert not is_elected(_cand("6", "A", "SP", "1", sittot="SUPLENTE"))


def test_write_electoral_files_emits_index_and_shards(tmp_path: Path) -> None:
    candidates = [
        _cand("6", "A", "SP", "1", situ="APTO"),
        _cand("6", "B", "RJ", "2", situ="INAPTO"),
        _cand("1", "PRES", "SP", "3"),
    ]
    index = build_index(candidates, year=2022)
    written = write_electoral_files(index, build_shards(candidates), tmp_path)
    assert written == 3  # (dep-federal,SP) (dep-federal,RJ) (presidente,BR)

    saved_index = json.loads((tmp_path / "index.json").read_text(encoding="utf-8"))
    assert saved_index["candidate_count"] == 3
    sp = json.loads((tmp_path / "deputado-federal" / "SP.json").read_text(encoding="utf-8"))
    assert sp["position"] == "deputado-federal" and sp["uf"] == "SP" and sp["count"] == 1
    assert (tmp_path / "presidente" / "BR.json").exists()
