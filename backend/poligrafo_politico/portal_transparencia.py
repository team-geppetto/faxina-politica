from __future__ import annotations

import json
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

JsonObject = dict[str, Any]
UrlOpen = Callable[..., Any]


PORTAL_BASE_URL = "https://api.portaldatransparencia.gov.br"
SANCTION_SOURCES = ("ceis", "cnep", "cepim")
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


@dataclass(frozen=True)
class PortalConfig:
    api_key: str
    timeout_seconds: float = 30.0
    min_interval_seconds: float = 0.2
    max_retries: int = 4
    backoff_seconds: float = 1.0
    user_agent: str = "poligrafo-politico/0.1"


class PortalTransparenciaError(RuntimeError):
    """Raised when Portal da Transparência API access fails."""


class PortalTransparenciaClient:
    def __init__(
        self,
        config: PortalConfig,
        base_url: str = PORTAL_BASE_URL,
        url_open: UrlOpen = urlopen,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.config = config
        self.base_url = base_url.rstrip("/")
        self.url_open = url_open
        self.sleep = sleep

    def fetch_sanctions_for_tax_id(self, tax_id: str) -> list[JsonObject]:
        clean_tax_id = only_digits(tax_id)
        sanctions: list[JsonObject] = []

        for source in SANCTION_SOURCES:
            if source == "cepim" and len(clean_tax_id) != 14:
                continue
            sanctions.extend(self.fetch_source(source, clean_tax_id))

        return sanctions

    def fetch_source(self, source: str, tax_id: str) -> list[JsonObject]:
        param_name = "cnpjSancionado" if source == "cepim" else "codigoSancionado"
        payload = self.request_json(f"/api-de-dados/{source}", {param_name: tax_id, "pagina": 1})
        return [normalize_sanction(source, item, tax_id) for item in payload]

    def request_json(self, endpoint: str, params: JsonObject | None = None) -> list[JsonObject]:
        url = self.build_url(endpoint, params)
        headers = {
            "Accept": "application/json",
            "User-Agent": self.config.user_agent,
            "chave-api-dados": self.config.api_key,
        }

        for attempt in range(self.config.max_retries + 1):
            try:
                request = Request(url, headers=headers)
                with self.url_open(request, timeout=self.config.timeout_seconds) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                self.sleep(self.config.min_interval_seconds)
                return payload if isinstance(payload, list) else [payload]
            except HTTPError as error:
                if error.code not in RETRYABLE_STATUS_CODES or attempt >= self.config.max_retries:
                    raise PortalTransparenciaError(
                        f"HTTP {error.code} while requesting {url}"
                    ) from error
                self.sleep(self._retry_delay(error.headers, attempt))
            except (OSError, URLError) as error:
                # Cobre URLError e erros de socket crus que não vêm embrulhados nele:
                # TimeoutError, ConnectionResetError e BrokenPipeError (conexão derrubada no
                # meio da leitura) — todos OSError. Sem isso, um broken pipe escapava e
                # derrubava a varredura inteira em vez de ser retentado.
                if attempt >= self.config.max_retries:
                    raise PortalTransparenciaError(
                        f"Network error while requesting {url}: {error}"
                    ) from error
                self.sleep(self._retry_delay(None, attempt))
            except json.JSONDecodeError as error:
                raise PortalTransparenciaError(f"Invalid JSON returned by {url}") from error

        raise PortalTransparenciaError(f"Request failed after retries: {url}")

    def _retry_delay(self, headers: Any, attempt: int) -> float:
        retry_after = headers.get("Retry-After") if headers else None
        if retry_after:
            try:
                return float(retry_after)
            except ValueError:
                pass
        return self.config.backoff_seconds * (2**attempt)

    def build_url(self, endpoint: str, params: JsonObject | None = None) -> str:
        base = f"{self.base_url}/{endpoint.lstrip('/')}"
        if not params:
            return base

        return f"{base}?{urlencode(params)}"


def normalize_sanction(source: str, item: JsonObject, tax_id: str) -> JsonObject:
    sanctioned = item.get("sancionado") or item.get("pessoa") or item.get("pessoaJuridica") or {}
    sanction_type = item.get("tipoSancao") or {}
    sanctioning_body = item.get("orgaoSancionador") or item.get("orgaoSuperior") or {}

    return {
        "source": source.upper(),
        "source_id": item.get("id"),
        "queried_tax_id": tax_id,
        "sanctioned_name": first_present(
            sanctioned,
            "nome",
            "nomeExibicao",
            "razaoSocialReceita",
            "nomeFantasiaReceita",
        ),
        "sanctioned_tax_id": only_digits(
            first_present(sanctioned, "codigoFormatado", "cnpjFormatado", "cpfFormatado") or tax_id
        ),
        "sanction_type": first_present(sanction_type, "descricaoResumida", "descricaoPortal"),
        "sanctioning_body": first_present(sanctioning_body, "nome", "nomeOrgao", "descricao"),
        "start_date": item.get("dataInicioSancao"),
        "end_date": item.get("dataFimSancao"),
        "publication_date": item.get("dataPublicacaoSancao"),
        "process_number": item.get("numeroProcesso"),
        "publication_url": item.get("linkPublicacao"),
        "reason": item.get("motivo"),
    }


def first_present(payload: JsonObject, *keys: str) -> Any:
    for key in keys:
        value = payload.get(key)
        if value:
            return value

    return None


def only_digits(value: Any) -> str:
    return "".join(character for character in str(value or "") if character.isdigit())
