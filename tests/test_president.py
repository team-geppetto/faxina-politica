from __future__ import annotations

import json
from pathlib import Path

from poligrafo_politico.president import (
    PRESIDENT_MONTHLY_SALARY,
    build_executive_output,
    build_payload,
    download_president_photo,
    fetch_candidate_detail,
    load_tse_profile,
)


class FakeResponse:
    def __init__(self, data: bytes) -> None:
        self.data = data

    def __enter__(self) -> FakeResponse:
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def read(self, size: int = -1) -> bytes:
        return self.data


def _prop(
    pid: int, tipo: str, situacao: str, numero: int = 1, ano: int = 2026, ementa: str = ""
) -> dict:
    return {
        "id": pid,
        "siglaTipo": tipo,
        "numero": numero,
        "ano": ano,
        "ementa": ementa,
        "ultimoStatus": {"descricaoSituacao": situacao},
    }


def _author(pid: int, tipo_autor: str) -> dict:
    return {"idProposicao": pid, "tipoAutor": tipo_autor}


def _theme(pid: int, tema: str) -> dict:
    return {"uriProposicao": f"https://x/api/v2/proposicoes/{pid}", "tema": tema}


def test_build_executive_output_keeps_only_mpv_from_executive() -> None:
    propositions = [
        _prop(1, "MPV", "Transformada em Norma Jurídica", ementa="Abre crédito extraordinário."),
        _prop(2, "MPV", "Arquivada"),
        _prop(3, "PL", "Aprovado"),  # não é MPV -> fora, mesmo com autor Executivo
    ]
    authors = [
        _author(1, "Órgão do Poder Executivo"),
        _author(2, "Órgão do Poder Executivo"),
        _author(3, "Órgão do Poder Executivo"),  # PL não entra (não é MPV)
        _author(1, "Deputado(a)"),  # duplicata de outro tipo de autor -> não deve dobrar contagem
    ]
    themes = [_theme(1, "Economia")]

    output = build_executive_output([(propositions, authors, themes)])

    assert output["issued"] == 2
    assert output["became_law"] == 1
    assert output["archived"] == 1
    ids = [p["id"] for p in output["propositions"]]
    assert set(ids) == {1, 2}
    mp1 = next(p for p in output["propositions"] if p["id"] == 1)
    assert mp1["ementa"] == "Abre crédito extraordinário."
    assert mp1["theme"] == "Economia"
    assert mp1["outcome"] == "became_law"
    assert mp1["url"].endswith("idProposicao=1")


def test_build_executive_output_dedupes_by_proposition_id_across_years() -> None:
    propositions = [_prop(1, "MPV", "Aguardando Parecer")]
    authors = [_author(1, "Órgão do Poder Executivo")]
    years_data = [(propositions, authors, []), (propositions, authors, [])]

    output = build_executive_output(years_data)

    assert output["issued"] == 1  # não conta duas vezes o mesmo id em anos diferentes


def test_build_executive_output_ignores_non_executive_authors() -> None:
    propositions = [_prop(1, "MPV", "Aprovado")]
    authors = [_author(1, "Deputado(a)")]  # tipoAutor != Executivo -> ignorado

    output = build_executive_output([(propositions, authors, [])])

    assert output["issued"] == 0


def test_load_tse_profile_returns_elected_candidate(tmp_path: Path) -> None:
    shard_dir = tmp_path / "2022" / "presidente"
    shard_dir.mkdir(parents=True)
    shard = {
        "candidates": [
            {"name": "FULANO", "election_result": "NÃO ELEITO"},
            {"name": "LUIZ INÁCIO LULA DA SILVA", "party": "PT", "election_result": "ELEITO"},
        ]
    }
    (shard_dir / "BR.json").write_text(json.dumps(shard), encoding="utf-8")

    profile = load_tse_profile(tmp_path, 2022)

    assert profile is not None
    assert profile["name"] == "LUIZ INÁCIO LULA DA SILVA"
    assert profile["party"] == "PT"


def test_load_tse_profile_returns_none_when_missing(tmp_path: Path) -> None:
    assert load_tse_profile(tmp_path, 2022) is None


def test_build_payload_shapes_profile_compensation_and_production() -> None:
    executive_output = {
        "issued": 2,
        "became_law": 1,
        "archived": 1,
        "rejected": 0,
        "withdrawn": 0,
        "pending": 0,
        "propositions": [],
    }
    tse_profile = {
        "name": "LUIZ INÁCIO LULA DA SILVA",
        "ballot_name": "LULA",
        "party": "PT",
        "state": "BR",
        "candidacy_status": "APTO",
        "election_result": "ELEITO",
    }

    payload = build_payload(executive_output, tse_profile, 2022, [2023, 2024, 2025, 2026])

    assert payload["profile"]["name"] == "LUIZ INÁCIO LULA DA SILVA"
    assert payload["profile"]["election_year"] == 2022
    assert payload["compensation"]["monthly_salary"] == PRESIDENT_MONTHLY_SALARY
    assert payload["executive_production"]["issued"] == 2
    assert payload["term_years"] == [2023, 2024, 2025, 2026]
    assert "score" not in payload  # perfil factual, sem score


def test_build_payload_handles_missing_tse_profile() -> None:
    payload = build_payload(
        {"issued": 0, "propositions": []}, None, 2022, [2023, 2024, 2025, 2026]
    )
    assert payload["profile"]["name"] is None


def test_fetch_candidate_detail_builds_expected_url_and_parses_json() -> None:
    captured: dict = {}

    def fake_url_open(request, timeout=None):
        captured["url"] = request.full_url
        captured["accept"] = request.get_header("Accept")
        return FakeResponse(json.dumps({"fotoUrl": "https://x/foto.jpg"}).encode("utf-8"))

    detail = fetch_candidate_detail(
        "280001607829", year=2022, election_id=2040602022, url_open=fake_url_open
    )

    assert detail == {"fotoUrl": "https://x/foto.jpg"}
    assert captured["accept"] == "application/json"
    assert captured["url"] == (
        "https://divulgacandcontas.tse.jus.br/divulga/rest/v1/candidatura/buscar/"
        "2022/BR/2040602022/candidato/280001607829"
    )


def test_download_president_photo_skips_when_file_exists(tmp_path: Path) -> None:
    dest = tmp_path / "president.jpg"
    dest.write_bytes(b"already-there")
    calls: list[str] = []

    def fake_url_open(request, timeout=None):
        calls.append(request.full_url)
        raise AssertionError("não deveria fazer chamada de rede")

    saved = download_president_photo("280001607829", dest, url_open=fake_url_open)

    assert saved is True
    assert calls == []
    assert dest.read_bytes() == b"already-there"


def test_download_president_photo_fetches_detail_then_photo(tmp_path: Path) -> None:
    dest = tmp_path / "sub" / "president.jpg"
    responses = {
        "detail": FakeResponse(json.dumps({"fotoUrl": "https://x/foto.jpg"}).encode("utf-8")),
        "photo": FakeResponse(b"JPEGDATA"),
    }

    def fake_url_open(request, timeout=None):
        if "candidatura/buscar" in request.full_url:
            return responses["detail"]
        return responses["photo"]

    saved = download_president_photo(
        "280001607829", dest, url_open=fake_url_open, sleep=lambda _s: None
    )

    assert saved is True
    assert dest.read_bytes() == b"JPEGDATA"


def test_download_president_photo_returns_false_without_foto_url(tmp_path: Path) -> None:
    dest = tmp_path / "president.jpg"

    def fake_url_open(request, timeout=None):
        return FakeResponse(json.dumps({"fotoUrl": None}).encode("utf-8"))

    saved = download_president_photo("280001607829", dest, url_open=fake_url_open)

    assert saved is False
    assert not dest.exists()
