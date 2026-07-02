"""Cliente e fontes do Senado Federal (FEAT-04/FEAT-36 — paridade ao Dep. Federal).

A API de Dados Abertos do Senado (`legis.senado.leg.br/dadosabertos`) é XML-native, mas
responde JSON com o header `Accept: application/json`; os envelopes vêm como dicts aninhados
(um item vira dict; vários, lista) — daí o helper `listify`. As despesas (CEAPS) saem como CSV
anual no portal de transparência (`;`/latin-1, 1 linha de preâmbulo), no mesmo espírito do
`tse.py`. Os normalizadores devolvem **os mesmos shapes internos** do pipeline da Câmara, para
reusar `fiscal_baseline`, `expenses_aggregate`, `compensation`, `legal_analysis` e `build_database`.
"""

from __future__ import annotations

import csv
import io
import shutil
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from poligrafo_politico.camara import HttpConfig
from poligrafo_politico.tse import normalize_name

JsonObject = dict[str, Any]
UrlOpen = Callable[..., Any]

SENADO_BASE_URL = "https://legis.senado.leg.br/dadosabertos"
# CEAPS: cota dos senadores, CSV anual (série histórica) do portal de transparência.
CEAPS_CSV_TEMPLATE = "http://www.senado.gov.br/transparencia/LAI/verba/despesa_ceaps_{year}.csv"
CSV_ENCODING = "latin-1"
CSV_DELIMITER = ";"

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}

# Subsídio é igual ao do deputado (paridade constitucional). Verba de gabinete e
# auxílio-moradia do Senado diferem da Câmara (valores públicos de referência 2026).
SENATE_MONTHLY_OFFICE_BUDGET = 139806.00
SENATE_MONTHLY_HOUSING_ALLOWANCE = 5577.62

# Classificação do voto registrado (SiglaDescricaoVoto) como participação efetiva.
EFFECTIVE_VOTES = {"Sim", "Não", "Nao", "Abstenção", "Abstencao", "Votou", "Obstrução", "Obstrucao"}
# Amostra mínima de votações p/ o pilar de ineficiência ser considerado significativo.
MIN_VOTING_SAMPLE = 10


def listify(value: Any) -> list:
    """Envelope XML→JSON: ausente → []; item único → [item]; lista → lista."""
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def ceaps_date_to_iso(value: Any) -> str | None:
    """CEAPS `DATA` é DD/MM/AAAA; converte para YYYY-MM-DD (ou None)."""
    text = str(value or "").strip()
    parts = text.split("/")
    if len(parts) != 3:
        return None
    day, month, year = parts
    return f"{year}-{month.zfill(2)}-{day.zfill(2)}"


def parse_br_money(value: Any) -> float:
    """'1.234,56' / '399,44' → float. Vazio/invalid → 0.0."""
    text = str(value or "").strip()
    if not text:
        return 0.0
    text = text.replace(".", "").replace(",", ".")
    try:
        return float(text)
    except ValueError:
        return 0.0


class SenadoApiError(RuntimeError):
    """Falha de acesso à API de Dados Abertos do Senado."""


class SenadoClient:
    def __init__(
        self,
        base_url: str = SENADO_BASE_URL,
        config: HttpConfig | None = None,
        url_open: UrlOpen = urlopen,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.config = config or HttpConfig()
        self.url_open = url_open
        self.sleep = sleep

    def fetch_senators(self) -> list[JsonObject]:
        data = self.request_json(f"{self.base_url}/senador/lista/atual")
        parlamentares = (
            data.get("ListaParlamentarEmExercicio", {}).get("Parlamentares", {}).get("Parlamentar")
        )
        return [normalize_senator(raw) for raw in listify(parlamentares)]

    def fetch_senator_detail(self, code: int | str) -> JsonObject:
        data = self.request_json(f"{self.base_url}/senador/{code}")
        return normalize_senator_detail(
            data.get("DetalheParlamentar", {}).get("Parlamentar", {}) or {}
        )

    def fetch_senator_authored_matters(self, code: int | str) -> list[JsonObject]:
        data = self.request_json(f"{self.base_url}/senador/{code}/autorias")
        autorias = (
            data.get("MateriasAutoriaParlamentar", {})
            .get("Parlamentar", {})
            .get("Autorias", {})
            .get("Autoria")
        )
        return listify(autorias)

    def fetch_senator_votings(self, code: int | str) -> list[JsonObject]:
        data = self.request_json(f"{self.base_url}/senador/{code}/votacoes")
        votacoes = (
            data.get("VotacaoParlamentar", {})
            .get("Parlamentar", {})
            .get("Votacoes", {})
            .get("Votacao")
        )
        return listify(votacoes)

    def request_json(self, url: str) -> JsonObject:
        headers = {"Accept": "application/json", "User-Agent": self.config.user_agent}
        for attempt in range(self.config.max_retries + 1):
            try:
                with self.url_open(
                    Request(url, headers=headers), timeout=self.config.timeout_seconds
                ) as response:
                    import json

                    return json.loads(response.read().decode("utf-8"))
            except HTTPError as error:
                if error.code not in RETRYABLE_STATUS_CODES or attempt >= self.config.max_retries:
                    raise SenadoApiError(f"HTTP {error.code} while requesting {url}") from error
                self.sleep(self.config.backoff_seconds * (2**attempt))
            except (TimeoutError, URLError) as error:
                if attempt >= self.config.max_retries:
                    raise SenadoApiError(f"Network error requesting {url}: {error}") from error
                self.sleep(self.config.backoff_seconds * (2**attempt))
        raise SenadoApiError(f"Request failed after retries: {url}")


def normalize_senator(raw: JsonObject) -> JsonObject:
    ident = raw.get("IdentificacaoParlamentar", {}) or {}
    return {
        "id": int(ident.get("CodigoParlamentar")) if ident.get("CodigoParlamentar") else None,
        "name": ident.get("NomeParlamentar"),
        "civil_name": ident.get("NomeCompletoParlamentar"),
        "party": (ident.get("SiglaPartidoParlamentar") or "").strip().upper() or None,
        "state": (ident.get("UfParlamentar") or "").strip().upper() or None,
        "photo_url": ident.get("UrlFotoParlamentar"),
        "email": ident.get("EmailParlamentar"),
        "page_url": ident.get("UrlPaginaParlamentar"),
        "status": "Exercício",
    }


def normalize_senator_detail(raw: JsonObject) -> JsonObject:
    ident = raw.get("IdentificacaoParlamentar", {}) or {}
    basics = raw.get("DadosBasicosParlamentar", {}) or {}
    return {
        "id": int(ident.get("CodigoParlamentar")) if ident.get("CodigoParlamentar") else None,
        "civil_name": ident.get("NomeCompletoParlamentar"),
        "birth_date": basics.get("DataNascimento"),
        "birth_state": basics.get("UfNaturalidade"),
        "birth_city": basics.get("Naturalidade"),
        "office": {"address": basics.get("EnderecoParlamentar")},
    }


# --- CEAPS (cota dos senadores) — CSV anual ---------------------------------------

def download_ceaps(
    year: int,
    dest_dir: str | Path,
    url_open: UrlOpen = urlopen,
    sleep: Callable[[float], None] = time.sleep,
    force: bool = False,
) -> Path:
    """Baixa o CSV anual do CEAPS para dest_dir/despesa_ceaps_<year>.csv. Retorna o caminho."""
    dest = Path(dest_dir)
    dest.mkdir(parents=True, exist_ok=True)
    target = dest / f"despesa_ceaps_{year}.csv"
    if target.exists() and not force:
        return target

    url = CEAPS_CSV_TEMPLATE.format(year=year)
    headers = {"User-Agent": "poligrafo-politico/0.1", "Accept": "text/csv,*/*"}
    for attempt in range(4):
        try:
            with url_open(Request(url, headers=headers), timeout=120.0) as response:
                with open(target, "wb") as out:
                    shutil.copyfileobj(response, out)
            return target
        except (TimeoutError, URLError, HTTPError):
            if attempt >= 3:
                raise
            sleep(2.0 * (2**attempt))
    return target


def iter_ceaps_rows(source: str | Path) -> list[JsonObject]:
    """Lê o CSV do CEAPS pulando a 1ª linha de preâmbulo ('ULTIMA ATUALIZACAO')."""
    text = Path(source).read_text(encoding=CSV_ENCODING).splitlines()
    if not text:
        return []
    # A 1ª linha é o carimbo de atualização; o cabeçalho real vem na 2ª.
    body = "\n".join(text[1:])
    return list(csv.DictReader(io.StringIO(body), delimiter=CSV_DELIMITER))


def build_ceaps_expenses(rows: list[JsonObject], senators: list[JsonObject]) -> list[JsonObject]:
    """Converte linhas do CEAPS no MESMO shape de `camara.normalize_expense`.

    O CEAPS é keyado pelo NOME do senador (maiúsculas); casa-se por nome normalizado
    contra a lista de senadores p/ obter o id (CodigoParlamentar). Linhas sem match
    (ex.: ex-senadores no histórico) são descartadas.
    """
    id_by_name = {normalize_name(s.get("name")): s["id"] for s in senators if s.get("id")}
    expenses: list[JsonObject] = []
    for row in rows:
        senator_id = id_by_name.get(normalize_name(row.get("SENADOR")))
        if senator_id is None:
            continue
        value = parse_br_money(row.get("VALOR_REEMBOLSADO"))
        expenses.append(
            {
                "deputy_id": senator_id,
                "year": int(row["ANO"]) if str(row.get("ANO") or "").isdigit() else None,
                "month": int(row["MES"]) if str(row.get("MES") or "").isdigit() else None,
                "expense_type": row.get("TIPO_DESPESA"),
                "supplier_name": row.get("FORNECEDOR"),
                "supplier_tax_id": row.get("CNPJ_CPF"),
                "document_date": ceaps_date_to_iso(row.get("DATA")),
                "document_value": value,
                "net_value": value,
            }
        )
    return expenses


# --- Pilares específicos do Senado (mesmo shape dos builders existentes) -----------

def build_voting_records(
    senators: list[JsonObject],
    votings_by_id: dict[int, list[JsonObject]],
    start_year: int | None = None,
) -> list[JsonObject]:
    """Faltas em votações nominais por senador (shape de `voting_analysis`).

    Incoerência (voto × orientação de bloco) NÃO é exposta pela API de votações do
    senador → `party_divergence_rate=None` (pilar degrada para neutro, ver Metodologia).
    """
    records = []
    for senator in senators:
        senator_id = senator.get("id")
        votings = votings_by_id.get(senator_id, [])
        if start_year is not None:
            votings = [v for v in votings if _voting_year(v) and _voting_year(v) >= start_year]
        total = len(votings)
        cast = sum(
            1 for v in votings if (v.get("SiglaDescricaoVoto") or "").strip() in EFFECTIVE_VOTES
        )
        absences = total - cast
        records.append(
            {
                "deputy_id": senator_id,
                "nominal_voting_count": total,
                "votes_cast": cast,
                "absences": absences,
                "absence_rate": round(absences / total, 4) if total else None,
                "participation_rate": round(cast / total, 4) if total else None,
                "party_divergence_rate": None,
                "has_sufficient_sample": total >= MIN_VOTING_SAMPLE,
            }
        )
    return records


def _voting_year(voting: JsonObject) -> int | None:
    date = (voting.get("SessaoPlenaria", {}) or {}).get("DataSessao") or ""
    return int(date[:4]) if date[:4].isdigit() else None


# Rótulos legíveis para códigos de voto (SiglaDescricaoVoto) quando a API não preenche
# DescricaoVoto — ausências justificadas do Senado têm códigos próprios (missão da Casa,
# licença etc.), diferente do "Ausente" simples da Câmara.
SENATE_VOTE_LABELS = {
    "MIS": "Ausente (missão oficial)",
    "LIC": "Ausente (licença)",
    "AP": "Ausente (justificada)",
    "P-NRV": "Não registrou voto",
    "NCO": "Não compareceu",
}


def describe_senate_vote(raw_vote: JsonObject) -> str:
    """Rótulo do voto do senador numa votação: usa DescricaoVoto, senão mapeia o código."""
    code = (raw_vote.get("SiglaDescricaoVoto") or "").strip()
    return raw_vote.get("DescricaoVoto") or SENATE_VOTE_LABELS.get(code) or code or "—"


def build_individual_vote_records(
    senators: list[JsonObject],
    votings_by_id: dict[int, list[JsonObject]],
    start_year: int | None = None,
) -> list[JsonObject]:
    """Histórico de votação nominal por senador: data, descrição, matéria/ementa, voto e resultado.

    Mesmo shape de saída de `voting_analysis.build_individual_vote_records` (campos
    `date`/`description`/`matter`/`result`/`vote`), com `ementa` a mais — a API do Senado
    já traz o texto da matéria por votação, sem precisar de outra chamada.
    """
    records = []
    for senator in senators:
        senator_id = senator.get("id")
        raw_votings = votings_by_id.get(senator_id, [])
        if start_year is not None:
            raw_votings = [
                v for v in raw_votings if _voting_year(v) and _voting_year(v) >= start_year
            ]
        votes = []
        for raw_vote in raw_votings:
            sessao = raw_vote.get("SessaoPlenaria") or {}
            materia = raw_vote.get("Materia") or {}
            votes.append(
                {
                    "date": sessao.get("DataSessao"),
                    "description": raw_vote.get("DescricaoVotacao"),
                    "matter": materia.get("DescricaoIdentificacao"),
                    "ementa": materia.get("Ementa"),
                    "result": raw_vote.get("DescricaoResultado"),
                    "vote": describe_senate_vote(raw_vote),
                }
            )
        votes.sort(key=lambda item: item.get("date") or "", reverse=True)
        records.append({"deputy_id": senator_id, "votes": votes})
    return records


def build_production_records(
    senators: list[JsonObject],
    autorias_by_id: dict[int, list[JsonObject]],
) -> list[JsonObject]:
    """Produção legislativa = nº de matérias de autoria (shape de `legislative`).

    v1: usa a CONTAGEM de autorias (não o desfecho/virou-norma, que exigiria rastrear a
    tramitação de cada matéria). `output_index` alimenta o percentil de produção.
    """
    records = []
    for senator in senators:
        senator_id = senator.get("id")
        autorias = autorias_by_id.get(senator_id, [])
        principal = sum(1 for a in autorias if a.get("IndicadorAutorPrincipal") == "Sim")
        records.append(
            {
                "deputy_id": senator_id,
                "authored_count": len(autorias),
                "principal_author_count": principal,
                "output_index": len(autorias),
            }
        )
    return records
