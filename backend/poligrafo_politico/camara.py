from __future__ import annotations

import json
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

JsonObject = dict[str, Any]
UrlOpen = Callable[..., Any]


CAMARA_BASE_URL = "https://dadosabertos.camara.leg.br/api/v2"
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


@dataclass(frozen=True)
class HttpConfig:
    timeout_seconds: float = 30.0
    max_retries: int = 3
    backoff_seconds: float = 1.0
    user_agent: str = "poligrafo-politico/0.1"


class CamaraApiError(RuntimeError):
    """Raised when Câmara dos Deputados API access fails."""


class CamaraClient:
    def __init__(
        self,
        base_url: str = CAMARA_BASE_URL,
        config: HttpConfig | None = None,
        url_open: UrlOpen = urlopen,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.config = config or HttpConfig()
        self.url_open = url_open
        self.sleep = sleep

    def fetch_deputies(self, page_size: int = 100) -> list[JsonObject]:
        deputies: list[JsonObject] = []
        params = {
            "itens": page_size,
            "pagina": 1,
            "ordem": "ASC",
            "ordenarPor": "nome",
        }

        for page in self.iter_pages("/deputados", params=params):
            deputies.extend(normalize_deputy(raw_deputy) for raw_deputy in page.get("dados", []))

        return deputies

    def fetch_deputy_detail(self, deputy_id: int) -> JsonObject:
        detail = self.request_json(self.build_url(f"/deputados/{deputy_id}"))
        return normalize_deputy_detail(detail.get("dados", {}))

    def fetch_deputy_expenses(
        self,
        deputy_id: int,
        year: int,
        page_size: int = 100,
    ) -> list[JsonObject]:
        expenses: list[JsonObject] = []
        params = {
            "ano": year,
            "itens": page_size,
            "pagina": 1,
            "ordem": "ASC",
        }

        for page in self.iter_pages(f"/deputados/{deputy_id}/despesas", params=params):
            expenses.extend(
                normalize_expense(deputy_id, raw_expense)
                for raw_expense in page.get("dados", [])
            )

        return expenses

    def fetch_deputy_events(
        self,
        deputy_id: int,
        start_date: str,
        end_date: str,
        page_size: int = 100,
    ) -> list[JsonObject]:
        return self.fetch_deputy_collection(
            deputy_id,
            "eventos",
            {
                "dataInicio": start_date,
                "dataFim": end_date,
                "itens": page_size,
                "pagina": 1,
            },
        )

    def fetch_deputy_speeches(
        self,
        deputy_id: int,
        start_date: str,
        end_date: str,
        page_size: int = 100,
    ) -> list[JsonObject]:
        return self.fetch_deputy_collection(
            deputy_id,
            "discursos",
            {
                "dataInicio": start_date,
                "dataFim": end_date,
                "itens": page_size,
                "pagina": 1,
            },
        )

    def fetch_deputy_bodies(
        self,
        deputy_id: int,
        start_date: str,
        end_date: str,
        page_size: int = 100,
    ) -> list[JsonObject]:
        return self.fetch_deputy_collection(
            deputy_id,
            "orgaos",
            {
                "dataInicio": start_date,
                "dataFim": end_date,
                "itens": page_size,
                "pagina": 1,
            },
        )

    def fetch_deputy_authored_propositions(
        self,
        deputy_id: int,
        year: int,
        page_size: int = 100,
    ) -> list[JsonObject]:
        params = {
            "ano": year,
            "idDeputadoAutor": deputy_id,
            "itens": page_size,
            "pagina": 1,
            "ordem": "ASC",
            "ordenarPor": "id",
        }
        propositions: list[JsonObject] = []

        for page in self.iter_pages("/proposicoes", params=params):
            propositions.extend(page.get("dados", []))

        return propositions

    def fetch_votings(
        self,
        start_date: str,
        end_date: str,
        page_size: int = 100,
    ) -> list[JsonObject]:
        params = {
            "dataInicio": start_date,
            "dataFim": end_date,
            "itens": page_size,
            "pagina": 1,
            "ordem": "DESC",
            "ordenarPor": "dataHoraRegistro",
        }
        votings: list[JsonObject] = []

        for page in self.iter_pages("/votacoes", params=params):
            votings.extend(normalize_voting(raw_voting) for raw_voting in page.get("dados", []))

        return votings

    def fetch_voting_votes(self, voting_id: str) -> list[JsonObject]:
        # This endpoint returns the full nominal-vote list in one response and
        # rejects pagination parameters (HTTP 400), so it is not paginated.
        page = self.request_json(self.build_url(f"/votacoes/{voting_id}/votos"))
        return [normalize_vote(raw_vote) for raw_vote in page.get("dados", [])]

    def fetch_voting_orientations(self, voting_id: str) -> list[JsonObject]:
        page = self.request_json(self.build_url(f"/votacoes/{voting_id}/orientacoes"))
        return [normalize_orientation(raw) for raw in page.get("dados", [])]

    def fetch_deputy_collection(
        self,
        deputy_id: int,
        collection: str,
        params: JsonObject,
    ) -> list[JsonObject]:
        records: list[JsonObject] = []

        for page in self.iter_pages(f"/deputados/{deputy_id}/{collection}", params=params):
            records.extend(page.get("dados", []))

        return records

    def iter_pages(self, endpoint: str, params: JsonObject | None = None) -> Iterator[JsonObject]:
        next_url: str | None = self.build_url(endpoint, params=params)
        visited_urls: set[str] = set()

        while next_url:
            if next_url in visited_urls:
                raise CamaraApiError(f"Pagination loop detected for URL: {next_url}")

            visited_urls.add(next_url)
            page = self.request_json(next_url)
            yield page
            next_url = get_next_link(page.get("links", []))

    def build_url(self, endpoint: str, params: JsonObject | None = None) -> str:
        if endpoint.startswith("http://") or endpoint.startswith("https://"):
            base = endpoint
        else:
            base = f"{self.base_url}/{endpoint.lstrip('/')}"

        if not params:
            return base

        return f"{base}?{urlencode(params)}"

    def request_json(self, url: str) -> JsonObject:
        headers = {
            "Accept": "application/json",
            "User-Agent": self.config.user_agent,
        }

        for attempt in range(self.config.max_retries + 1):
            request = Request(url, headers=headers)
            try:
                with self.url_open(request, timeout=self.config.timeout_seconds) as response:
                    return json.loads(response.read().decode("utf-8"))
            except HTTPError as error:
                if not self.should_retry(error.code, attempt):
                    raise CamaraApiError(f"HTTP {error.code} while requesting {url}") from error
                self.sleep(self.retry_delay(error.headers, attempt))
            except (TimeoutError, URLError) as error:
                # Raw socket timeouts (TimeoutError) are not wrapped in URLError;
                # treat both as transient and retry with backoff.
                if attempt >= self.config.max_retries:
                    message = f"Network error while requesting {url}: {error}"
                    raise CamaraApiError(message) from error
                self.sleep(self.retry_delay(None, attempt))
            except json.JSONDecodeError as error:
                raise CamaraApiError(f"Invalid JSON returned by {url}") from error

        raise CamaraApiError(f"Request failed after retries: {url}")

    def should_retry(self, status_code: int, attempt: int) -> bool:
        return status_code in RETRYABLE_STATUS_CODES and attempt < self.config.max_retries

    def retry_delay(self, headers: Any, attempt: int) -> float:
        retry_after = headers.get("Retry-After") if headers else None
        if retry_after:
            try:
                return float(retry_after)
            except ValueError:
                pass

        return self.config.backoff_seconds * (2**attempt)


def get_next_link(links: list[JsonObject]) -> str | None:
    for link in links:
        if link.get("rel") == "next" and link.get("href"):
            return str(link["href"])

    return None


def normalize_deputy(raw_deputy: JsonObject) -> JsonObject:
    return {
        "id": raw_deputy.get("id"),
        "uri": raw_deputy.get("uri"),
        "name": raw_deputy.get("nome"),
        "party": raw_deputy.get("siglaPartido"),
        "party_uri": raw_deputy.get("uriPartido"),
        "state": raw_deputy.get("siglaUf"),
        "legislature_id": raw_deputy.get("idLegislatura"),
        "photo_url": raw_deputy.get("urlFoto"),
        "email": raw_deputy.get("email"),
    }


def normalize_deputy_detail(raw_detail: JsonObject) -> JsonObject:
    current_status = raw_detail.get("ultimoStatus") or {}
    office = current_status.get("gabinete") or {}

    return {
        "id": raw_detail.get("id"),
        "civil_name": raw_detail.get("nomeCivil"),
        "birth_date": raw_detail.get("dataNascimento"),
        "birth_state": raw_detail.get("ufNascimento"),
        "birth_city": raw_detail.get("municipioNascimento"),
        "education": raw_detail.get("escolaridade"),
        "gender": raw_detail.get("sexo"),
        "website_url": raw_detail.get("urlWebsite"),
        "social_media": raw_detail.get("redeSocial") or [],
        "status": current_status.get("situacao"),
        "electoral_condition": current_status.get("condicaoEleitoral"),
        "status_date": current_status.get("data"),
        "office": {
            "name": office.get("nome"),
            "building": office.get("predio"),
            "room": office.get("sala"),
            "floor": office.get("andar"),
            "phone": office.get("telefone"),
            "email": office.get("email"),
        },
    }


def normalize_voting(raw_voting: JsonObject) -> JsonObject:
    last_proposition = raw_voting.get("ultimaApresentacaoProposicao") or {}
    return {
        "id": raw_voting.get("id"),
        "date": raw_voting.get("dataHoraRegistro") or raw_voting.get("data"),
        "description": raw_voting.get("descricao"),
        "body": raw_voting.get("siglaOrgao"),
        "approved": raw_voting.get("aprovacao"),
        "proposition_description": last_proposition.get("descricao"),
    }


def normalize_vote(raw_vote: JsonObject) -> JsonObject:
    deputy = raw_vote.get("deputado_") or raw_vote.get("deputado") or {}
    return {
        "deputy_id": deputy.get("id"),
        "deputy_name": deputy.get("nome"),
        "party": deputy.get("siglaPartido"),
        "state": deputy.get("siglaUf"),
        "vote_type": raw_vote.get("tipoVoto"),
        "registered_at": raw_vote.get("dataRegistroVoto"),
    }


def normalize_orientation(raw_orientation: JsonObject) -> JsonObject:
    return {
        "party_bloc": raw_orientation.get("siglaPartidoBloco")
        or raw_orientation.get("siglaBancada"),
        "orientation": raw_orientation.get("orientacaoVoto"),
        "leadership_type": raw_orientation.get("descricaoTipoLideranca"),
    }


def normalize_expense(deputy_id: int, raw_expense: JsonObject) -> JsonObject:
    return {
        "deputy_id": deputy_id,
        "year": raw_expense.get("ano"),
        "month": raw_expense.get("mes"),
        "expense_type": raw_expense.get("tipoDespesa"),
        "document_id": raw_expense.get("codDocumento"),
        "document_type": raw_expense.get("tipoDocumento"),
        "document_type_code": raw_expense.get("codTipoDocumento"),
        "document_date": raw_expense.get("dataDocumento"),
        "document_number": raw_expense.get("numDocumento"),
        "document_value": raw_expense.get("valorDocumento"),
        "document_url": raw_expense.get("urlDocumento"),
        "supplier_name": raw_expense.get("nomeFornecedor"),
        "supplier_tax_id": raw_expense.get("cnpjCpfFornecedor"),
        "net_value": raw_expense.get("valorLiquido"),
        "disallowed_value": raw_expense.get("valorGlosa"),
        "reimbursement_number": raw_expense.get("numRessarcimento"),
        "batch_id": raw_expense.get("codLote"),
        "installment": raw_expense.get("parcela"),
    }
