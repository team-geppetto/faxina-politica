from __future__ import annotations

import io
import zipfile

from poligrafo_politico.legal_analysis import (
    build_findings,
    build_legal_records,
    build_payload,
    calculate_legal_penalty,
    index_candidates,
    match_candidate,
)
from poligrafo_politico.tse import (
    download_consulta_cand,
    load_candidates,
    normalize_birth_date,
    normalize_candidate,
)


class _ZipResponse:
    def __init__(self, data: bytes) -> None:
        self.data = data

    def __enter__(self) -> _ZipResponse:
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def read(self) -> bytes:
        return self.data

CSV_HEADER = (
    "CD_CARGO;NM_CANDIDATO;NM_URNA_CANDIDATO;SG_UF;SG_PARTIDO;NR_CPF_CANDIDATO;"
    "DT_NASCIMENTO;SQ_CANDIDATO;DS_SITUACAO_CANDIDATURA;DS_DETALHE_SITUACAO_CAND"
)


def _row(name, uf, detalhe, cargo="6", birth="01/02/1970", sq="1"):
    return f'{cargo};{name};{name};{uf};ABC;000;{birth};{sq};APTO;{detalhe}'


def _cand(name, uf, detalhe, birth="01/02/1970", sq="1"):
    return normalize_candidate(
        {
            "CD_CARGO": "6",
            "NM_CANDIDATO": name,
            "SG_UF": uf,
            "DT_NASCIMENTO": birth,
            "DS_DETALHE_SITUACAO_CAND": detalhe,
            "SQ_CANDIDATO": sq,
        }
    )


def test_normalize_candidate_maps_csv_columns_and_birth_date() -> None:
    candidate = normalize_candidate(
        {
            "CD_CARGO": "6",
            "NM_CANDIDATO": "Aná Souzá",
            "SG_UF": "sp",
            "SG_PARTIDO": "abc",
            "DT_NASCIMENTO": "05/12/1970",
            "DS_DETALHE_SITUACAO_CAND": "INDEFERIDO",
        }
    )
    assert candidate["normalized_name"] == "ANA SOUZA"
    assert candidate["state"] == "SP"
    assert candidate["party"] == "ABC"
    assert candidate["birth_date"] == "1970-12-05"
    assert candidate["judgment_status"] == "INDEFERIDO"


def test_normalize_birth_date_handles_formats() -> None:
    assert normalize_birth_date("5/2/1970") == "1970-02-05"
    assert normalize_birth_date("1970-02-05") == "1970-02-05"
    assert normalize_birth_date("") == ""


def test_load_candidates_filters_by_position_code(tmp_path) -> None:
    csv_path = tmp_path / "consulta_cand_2022_SP.csv"
    csv_path.write_text(
        "\n".join(
            [
                CSV_HEADER,
                _row("ANA SOUZA", "SP", "DEFERIDO"),
                _row("VEREADOR X", "SP", "DEFERIDO", cargo="13"),  # not deputado federal
            ]
        ),
        encoding="latin-1",
    )
    candidates = load_candidates(str(csv_path))
    assert len(candidates) == 1
    assert candidates[0]["normalized_name"] == "ANA SOUZA"


def test_download_consulta_cand_extracts_csvs_and_skips_noncsv(tmp_path) -> None:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr(
            "consulta_cand_2022_SP.csv",
            (CSV_HEADER + "\n" + _row("ANA SOUZA", "SP", "DEFERIDO")).encode("latin-1"),
        )
        archive.writestr("leiame.txt", b"not a csv")
    payload = buffer.getvalue()

    dest = download_consulta_cand(
        2022,
        tmp_path,
        url_open=lambda request, timeout: _ZipResponse(payload),
        sleep=lambda seconds: None,
    )

    assert sorted(p.name for p in dest.glob("*.csv")) == ["consulta_cand_2022_SP.csv"]
    assert load_candidates(str(dest))[0]["normalized_name"] == "ANA SOUZA"


def test_download_consulta_cand_skips_when_already_present(tmp_path) -> None:
    (tmp_path / "consulta_cand_2022_SP.csv").write_text("x", encoding="latin-1")

    def must_not_download(request, timeout):
        raise AssertionError("should not hit the network when CSVs already exist")

    download_consulta_cand(
        2022, tmp_path, url_open=must_not_download, sleep=lambda seconds: None
    )


def test_build_findings_scores_indeferido_and_caps() -> None:
    findings = build_findings({"judgment_status": "INDEFERIDO"})
    assert findings[0]["points"] == 300
    assert calculate_legal_penalty(findings + [{"points": 400}]) == 400


def test_build_findings_empty_for_deferido() -> None:
    assert build_findings({"candidacy_status": "APTO", "judgment_status": "DEFERIDO"}) == []


def test_match_candidate_disambiguates_homonyms_by_birth_date() -> None:
    candidates = [
        _cand("JOSE SILVA", "SP", "DEFERIDO", birth="01/01/1960", sq="A"),
        _cand("JOSE SILVA", "SP", "INDEFERIDO", birth="02/02/1980", sq="B"),
    ]
    index = index_candidates(candidates)

    deputy = {"id": 1, "civil_name": "José Silva", "state": "SP", "birth_date": "1980-02-02"}
    candidate, status = match_candidate(deputy, index)
    assert status == "matched"
    assert candidate["sq_candidate"] == "B"

    # Without a birth-date match, homonyms stay ambiguous (no guessing).
    ambiguous_dep = {"id": 2, "civil_name": "José Silva", "state": "SP", "birth_date": "1999-09-09"}
    _, status2 = match_candidate(ambiguous_dep, index)
    assert status2 == "ambiguous"


def test_build_payload_reports_match_and_finding_counts() -> None:
    deputies = [
        {"id": 1, "name": "Ana", "civil_name": "ANA SOUZA", "party": "ABC", "state": "SP",
         "birth_date": "1970-12-05"},
    ]
    candidates = [_cand("Ana Souza", "SP", "INDEFERIDO", birth="05/12/1970", sq="1")]
    payload = build_payload(deputies, candidates, year=2022, source="x.csv")
    assert payload["status"] == "ok"
    assert payload["matched_count"] == 1
    assert payload["penalized_count"] == 1
    assert payload["max_legal_penalty"] == 400
    assert build_legal_records(deputies, candidates)[0]["legal_penalty"] == 300
