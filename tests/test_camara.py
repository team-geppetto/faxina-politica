from __future__ import annotations

import json
from io import BytesIO
from urllib.error import HTTPError

import pytest
from poligrafo_politico.camara import (
    CamaraClient,
    HttpConfig,
    normalize_deputy,
    normalize_deputy_detail,
    normalize_expense,
)


class FakeResponse:
    def __init__(self, payload: dict) -> None:
        self.payload = payload

    def __enter__(self) -> FakeResponse:
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def read(self) -> bytes:
        return json.dumps(self.payload).encode("utf-8")


def test_fetch_deputies_follows_next_page() -> None:
    pages = [
        {
            "dados": [
                {
                    "id": 1,
                    "uri": "https://example.test/deputados/1",
                    "nome": "Ana Silva",
                    "siglaPartido": "ABC",
                    "uriPartido": "https://example.test/partidos/1",
                    "siglaUf": "SP",
                    "idLegislatura": 57,
                    "urlFoto": "https://example.test/foto.jpg",
                    "email": "ana@example.test",
                }
            ],
            "links": [{"rel": "next", "href": "https://api.test/deputados?pagina=2"}],
        },
        {
            "dados": [
                {
                    "id": 2,
                    "uri": "https://example.test/deputados/2",
                    "nome": "Bruno Souza",
                    "siglaPartido": "XYZ",
                    "siglaUf": "RJ",
                    "idLegislatura": 57,
                }
            ],
            "links": [],
        },
    ]
    requested_urls: list[str] = []

    def fake_url_open(request, timeout: float) -> FakeResponse:
        requested_urls.append(request.full_url)
        return FakeResponse(pages.pop(0))

    client = CamaraClient(
        base_url="https://api.test",
        config=HttpConfig(backoff_seconds=0),
        url_open=fake_url_open,
    )

    deputies = client.fetch_deputies(page_size=100)

    assert requested_urls == [
        "https://api.test/deputados?itens=100&pagina=1&ordem=ASC&ordenarPor=nome",
        "https://api.test/deputados?pagina=2",
    ]
    assert [deputy["name"] for deputy in deputies] == ["Ana Silva", "Bruno Souza"]
    assert deputies[0]["state"] == "SP"


def test_request_json_retries_http_429() -> None:
    attempts = {"count": 0}

    def fake_url_open(request, timeout: float) -> FakeResponse:
        attempts["count"] += 1
        if attempts["count"] == 1:
            raise HTTPError(
                url=request.full_url,
                code=429,
                msg="Too Many Requests",
                hdrs=None,
                fp=BytesIO(),
            )
        return FakeResponse({"dados": [], "links": []})

    client = CamaraClient(
        base_url="https://api.test",
        config=HttpConfig(max_retries=1, backoff_seconds=0),
        url_open=fake_url_open,
        sleep=lambda seconds: None,
    )

    assert client.request_json("https://api.test/deputados") == {"dados": [], "links": []}
    assert attempts["count"] == 2


@pytest.mark.parametrize(
    ("raw_deputy", "expected"),
    [
        (
            {"id": 10, "nome": "Carla Lima", "siglaPartido": "DEF", "siglaUf": "MG"},
            {"id": 10, "name": "Carla Lima", "party": "DEF", "state": "MG"},
        )
    ],
)
def test_normalize_deputy(raw_deputy: dict, expected: dict) -> None:
    normalized = normalize_deputy(raw_deputy)

    for key, value in expected.items():
        assert normalized[key] == value


def test_normalize_deputy_detail_omits_cpf_and_maps_office() -> None:
    normalized = normalize_deputy_detail(
        {
            "id": 1,
            "nomeCivil": "ANA SILVA",
            "cpf": "00000000000",
            "dataNascimento": "1980-01-01",
            "ufNascimento": "SP",
            "municipioNascimento": "São Paulo",
            "escolaridade": "Superior",
            "sexo": "F",
            "redeSocial": ["https://example.test/ana"],
            "ultimoStatus": {
                "situacao": "Exercício",
                "condicaoEleitoral": "Titular",
                "data": "2023-02-01",
                "gabinete": {"nome": "101", "telefone": "3215-0000"},
            },
        }
    )

    assert "cpf" not in normalized
    assert normalized["civil_name"] == "ANA SILVA"
    assert normalized["office"]["name"] == "101"
    assert normalized["status"] == "Exercício"


def test_normalize_expense_maps_ceap_fields() -> None:
    normalized = normalize_expense(
        1,
        {
            "ano": 2026,
            "mes": 3,
            "tipoDespesa": "COMBUSTÍVEIS",
            "codDocumento": "123",
            "nomeFornecedor": "POSTO TESTE",
            "cnpjCpfFornecedor": "12345678000199",
            "valorLiquido": 150.25,
            "valorGlosa": 0,
        },
    )

    assert normalized["deputy_id"] == 1
    assert normalized["year"] == 2026
    assert normalized["expense_type"] == "COMBUSTÍVEIS"
    assert normalized["supplier_tax_id"] == "12345678000199"
    assert normalized["net_value"] == 150.25
