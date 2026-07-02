from __future__ import annotations

import json

from poligrafo_politico.portal_transparencia import (
    PortalConfig,
    PortalTransparenciaClient,
    normalize_sanction,
    only_digits,
)


class FakeResponse:
    def __init__(self, payload: list[dict]) -> None:
        self.payload = payload

    def __enter__(self) -> FakeResponse:
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def read(self) -> bytes:
        return json.dumps(self.payload).encode("utf-8")


def test_only_digits_removes_formatting() -> None:
    assert only_digits("12.345.678/0001-90") == "12345678000190"


def test_portal_client_queries_sanction_sources_with_api_key_header() -> None:
    requested_urls: list[str] = []
    requested_keys: list[str] = []

    def fake_url_open(request, timeout: float) -> FakeResponse:
        requested_urls.append(request.full_url)
        requested_keys.append(request.headers["Chave-api-dados"])
        return FakeResponse([])

    client = PortalTransparenciaClient(
        PortalConfig(api_key="test-key", min_interval_seconds=0),
        base_url="https://portal.test",
        url_open=fake_url_open,
        sleep=lambda seconds: None,
    )

    assert client.fetch_sanctions_for_tax_id("12.345.678/0001-90") == []
    assert requested_keys == ["test-key", "test-key", "test-key"]
    assert requested_urls == [
        "https://portal.test/api-de-dados/ceis?codigoSancionado=12345678000190&pagina=1",
        "https://portal.test/api-de-dados/cnep?codigoSancionado=12345678000190&pagina=1",
        "https://portal.test/api-de-dados/cepim?cnpjSancionado=12345678000190&pagina=1",
    ]


def test_portal_client_retries_on_timeout_then_succeeds() -> None:
    attempts = {"n": 0}

    def flaky_url_open(request, timeout: float) -> FakeResponse:
        attempts["n"] += 1
        if attempts["n"] == 1:
            raise TimeoutError("read timed out")
        return FakeResponse([{"id": 1}])

    client = PortalTransparenciaClient(
        PortalConfig(api_key="k", min_interval_seconds=0, backoff_seconds=0),
        base_url="https://portal.test",
        url_open=flaky_url_open,
        sleep=lambda seconds: None,
    )

    result = client.request_json("/api-de-dados/ceis", {"codigoSancionado": "1"})
    assert result == [{"id": 1}]
    assert attempts["n"] == 2  # first attempt timed out, retry succeeded


def test_portal_client_retries_on_broken_pipe_then_succeeds() -> None:
    # BrokenPipeError (OSError) é levantado cru durante o read — antes escapava e derrubava
    # a varredura; agora deve ser retentado como qualquer erro de rede transitório.
    attempts = {"n": 0}

    def flaky_url_open(request, timeout: float) -> FakeResponse:
        attempts["n"] += 1
        if attempts["n"] == 1:
            raise BrokenPipeError(32, "Broken pipe")
        return FakeResponse([{"id": 7}])

    client = PortalTransparenciaClient(
        PortalConfig(api_key="k", min_interval_seconds=0, backoff_seconds=0),
        base_url="https://portal.test",
        url_open=flaky_url_open,
        sleep=lambda seconds: None,
    )

    result = client.request_json("/api-de-dados/ceis", {"codigoSancionado": "1"})
    assert result == [{"id": 7}]
    assert attempts["n"] == 2  # primeiro broken pipe, retry teve sucesso


def test_normalize_sanction_maps_nested_fields() -> None:
    normalized = normalize_sanction(
        "ceis",
        {
            "id": 10,
            "sancionado": {"nome": "Empresa A", "codigoFormatado": "12.345.678/0001-90"},
            "tipoSancao": {"descricaoResumida": "Inidônea"},
            "orgaoSancionador": {"nome": "CGU"},
            "dataInicioSancao": "01/01/2026",
            "linkPublicacao": "https://example.test",
        },
        "12345678000190",
    )

    assert normalized["source"] == "CEIS"
    assert normalized["sanctioned_name"] == "Empresa A"
    assert normalized["sanctioned_tax_id"] == "12345678000190"
    assert normalized["sanction_type"] == "Inidônea"
    assert normalized["sanctioning_body"] == "CGU"
