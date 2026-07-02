"""Produção legislativa por deputado (FEAT-21).

Mede o que o deputado de fato produz e o desfecho das suas proposições, usando os
**arquivos em massa** de Dados Abertos da Câmara (eficiente: 2 arquivos por ano, em vez
de uma chamada por proposição):

- `proposicoes-<ano>.json`        → tipo, `ultimoStatus.descricaoSituacao`, `keywords` (temas)
- `proposicoesAutores-<ano>.json` → autoria (idProposicao → idDeputadoAutor, proponente)

Como uma lei costuma levar anos para tramitar, agregamos a **legislatura corrente**
(2023–2026) — usar só o ano corrente deixaria quase tudo "tramitando".
"""

from __future__ import annotations

import argparse
import gzip
import http.client
import json
import time
import urllib.request
from collections import Counter, defaultdict
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import URLError

from poligrafo_politico.io import write_json
from poligrafo_politico.self_interest import (
    PARLIAMENTARY_TERMS,
    PRIVILEGE_TERMS,
    matches_self_interest,
)

PROPOSITIONS_URL = "https://dadosabertos.camara.leg.br/arquivos/proposicoes/json/proposicoes-{year}.json"
AUTHORS_URL = (
    "https://dadosabertos.camara.leg.br/arquivos/proposicoesAutores/json/"
    "proposicoesAutores-{year}.json"
)
THEMES_URL = (
    "https://dadosabertos.camara.leg.br/arquivos/proposicoesTemas/json/"
    "proposicoesTemas-{year}.json"
)

# Página pública de tramitação na Câmara (para o cidadão ler a proposição na íntegra).
PROPOSITION_PAGE_URL = "https://www.camara.leg.br/proposicoesWeb/fichadetramitacao?idProposicao={id}"
# Proposições normativas (substantivas) — o que conta como "produção legislativa".
SUBSTANTIVE_TYPES = {"PL", "PLP", "PEC", "PLV", "PDL", "PDC", "PRC", "MPV"}
# Bônus por proposição que virou norma jurídica (entrega concreta).
BECAME_LAW_BONUS = 10
CURRENT_LEGISLATURE_YEARS = [2023, 2024, 2025, 2026]

UrlOpen = Callable[[str], object]


def classify_outcome(situacao: str | None) -> str:
    """Mapeia a situação da Câmara para uma categoria de desfecho."""
    s = (situacao or "").strip().lower()
    if not s:
        return "unknown"
    if "norma jurídica" in s or "norma juridica" in s or "transformad" in s:
        return "became_law"
    if "rejeitad" in s:
        return "rejected"
    if "arquivad" in s:
        return "archived"
    if "retirad" in s:
        return "withdrawn"
    if "vetad" in s:
        return "vetoed"
    return "pending"


def _dados(payload: object) -> list[dict]:
    if isinstance(payload, dict):
        return payload.get("dados", [])
    return payload if isinstance(payload, list) else []


def _prop_id_from_uri(uri: str) -> int | None:
    tail = (uri or "").rstrip("/").rsplit("/", 1)[-1]
    return int(tail) if tail.isdigit() else None


YearData = tuple[list[dict], list[dict], list[dict]]


def build_legislative_records(years_data: list[YearData]) -> list[dict]:
    """Agrega autoria + desfecho + temas oficiais por deputado.

    Cada item de `years_data` é (proposições, autores, temas) de um ano.
    """
    prop_index: dict[int, dict] = {}
    theme_index: dict[int, list[str]] = defaultdict(list)
    for propositions, _authors, themes in years_data:
        for prop in propositions:
            prop_id = prop.get("id")
            if prop_id is None:
                continue
            status = prop.get("ultimoStatus") or {}
            prop_index[int(prop_id)] = {
                "type": prop.get("siglaTipo"),
                "outcome": classify_outcome(status.get("descricaoSituacao")),
                # Sinal factual de "interesse próprio" (FEAT-23) — fora do score.
                "self_interest": matches_self_interest(
                    f"{prop.get('ementa') or ''} {prop.get('keywords') or ''}"
                ),
                # Detalhes p/ listar as leis (FEAT — "quais leis", não só quantas).
                "numero": prop.get("numero"),
                "ano": prop.get("ano"),
                "ementa": prop.get("ementa"),
            }
        for entry in themes:
            prop_id = _prop_id_from_uri(entry.get("uriProposicao", ""))
            theme = entry.get("tema")
            if prop_id is not None and theme:
                theme_index[prop_id].append(theme)

    agg: dict[int, dict] = defaultdict(
        lambda: {
            "authored": 0,
            "self_interest": 0,
            "outcomes": Counter(),
            "themes": Counter(),
            "propositions": [],
        }
    )
    for _propositions, authors, _themes in years_data:
        for author in authors:
            if str(author.get("proponente")) != "1":
                continue  # só o proponente principal (evita inflar coautorias)
            if author.get("tipoAutor") and author["tipoAutor"] != "Deputado(a)":
                continue
            dep_id = author.get("idDeputadoAutor")
            prop_id = author.get("idProposicao")
            if dep_id is None or prop_id is None:
                continue
            info = prop_index.get(int(prop_id))
            if not info or info["type"] not in SUBSTANTIVE_TYPES:
                continue
            rec = agg[int(dep_id)]
            rec["authored"] += 1
            rec["outcomes"][info["outcome"]] += 1
            if info.get("self_interest"):
                rec["self_interest"] += 1
            themes = theme_index.get(int(prop_id), [])
            for theme in themes:
                rec["themes"][theme] += 1
            # Detalhe completo da proposição de autoria (qual, ementa, tema, desfecho, link) —
            # para o cidadão julgar. A lista cheia vai p/ um arquivo por deputado (não infla o
            # database.json); o card carrega sob demanda.
            rec["propositions"].append(
                {
                    "id": int(prop_id),
                    "type": info["type"],
                    "numero": info.get("numero"),
                    "ano": info.get("ano"),
                    "ementa": info.get("ementa"),
                    "theme": themes[0] if themes else None,
                    "outcome": info["outcome"],
                    "url": PROPOSITION_PAGE_URL.format(id=int(prop_id)),
                }
            )

    records = []
    for dep_id, rec in agg.items():
        outcomes = rec["outcomes"]
        became_law = outcomes.get("became_law", 0)
        top_themes = rec["themes"].most_common(8)
        records.append(
            {
                "deputy_id": dep_id,
                "authored_substantive": rec["authored"],
                "became_law": became_law,
                "archived": outcomes.get("archived", 0),
                "rejected": outcomes.get("rejected", 0),
                "withdrawn": outcomes.get("withdrawn", 0),
                "pending": outcomes.get("pending", 0),
                # Índice de produção: volume + forte bônus por virar lei.
                "output_index": rec["authored"] + BECAME_LAW_BONUS * became_law,
                # Sinal factual de interesse próprio (FEAT-23) — informativo, fora do score.
                "self_interest_count": rec["self_interest"],
                # Temas OFICIAIS da Câmara (fato) — agrupamento editorial fica no frontend.
                "themes": [{"theme": theme, "count": count} for theme, count in top_themes],
                "top_themes": [theme for theme, _ in top_themes[:6]],
                # Lista COMPLETA das proposições de autoria (todos os desfechos), ordenada por
                # ano/id desc. Fica no `record` para gerar os arquivos por deputado; é REMOVIDA do
                # legislative.json/database.json (build_payload a descarta) para não inflar.
                "propositions": sorted(
                    rec["propositions"],
                    key=lambda prop: (prop.get("ano") or 0, prop.get("id") or 0),
                    reverse=True,
                ),
            }
        )
    records.sort(key=lambda r: r["deputy_id"])
    return records


def write_proposition_files(records: list[dict], output_dir: str | Path) -> int:
    """Escreve um arquivo por deputado com a lista COMPLETA de proposições de autoria.

    O frontend carrega `data/propositions/<deputy_id>.json` sob demanda (evita inflar o
    `database.json` com 32 mil proposições). Retorna o nº de arquivos escritos.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for record in records:
        props = record.get("propositions", [])
        write_json(
            output_dir / f"{record['deputy_id']}.json",
            {"deputy_id": record["deputy_id"], "count": len(props), "propositions": props},
        )
    return len(records)


def build_payload(records: list[dict], years: list[int]) -> dict:
    """Monta o legislative.json a partir dos records — **sem** a lista cheia de proposições."""
    trimmed = [{k: v for k, v in record.items() if k != "propositions"} for record in records]
    return {
        "source": "camara_dados_abertos_arquivos",
        "source_url": PROPOSITIONS_URL.split("{", maxsplit=1)[0],
        "generated_at": datetime.now(UTC).isoformat(),
        "years": years,
        "substantive_types": sorted(SUBSTANTIVE_TYPES),
        # Rubrica versionada do sinal de interesse próprio (FEAT-23), para auditoria.
        "self_interest_rubric": {
            "privilege_terms": list(PRIVILEGE_TERMS),
            "parliamentary_terms": list(PARLIAMENTARY_TERMS),
            "note": (
                "Conta proposições de autoria cujo texto (ementa+keywords) menciona "
                "remuneração/privilégio do próprio Legislativo. Sinal factual e conservador, "
                "informativo, FORA do score."
            ),
        },
        "count": len(trimmed),
        "records": trimmed,
    }


def _default_url_open(url: str) -> object:
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            # Os arquivos têm 100+ MB e a conexão trunca em transferências longas; pedir gzip
            # reduz ~10x o tráfego e evita o IncompleteRead.
            "Accept-Encoding": "gzip",
            "User-Agent": "Mozilla/5.0 (poligrafo-politico)",
        },
    )
    return urllib.request.urlopen(request, timeout=180)  # noqa: S310


def _read_response_bytes(response: object) -> bytes:
    """Lê o corpo, descomprimindo se o servidor respondeu com gzip."""
    data = response.read()  # type: ignore[attr-defined]
    headers = getattr(response, "headers", None)
    encoding = (headers.get("Content-Encoding") or "").lower() if headers is not None else ""
    if encoding == "gzip":
        data = gzip.decompress(data)
    return data


def _read_json(
    url: str,
    url_open: UrlOpen,
    retries: int = 4,
    sleep: Callable[[float], None] = time.sleep,
) -> list[dict]:
    """Lê e decodifica um arquivo em massa, com retry/backoff.

    Os arquivos da Câmara são grandes (100+ MB) e a conexão às vezes cai no meio
    (`IncompleteRead`) — reabrir e tentar de novo resolve o transitório.
    """
    last_error: Exception | None = None
    for attempt in range(retries):
        try:
            with url_open(url) as response:  # type: ignore[union-attr]
                return _dados(json.loads(_read_response_bytes(response)))
        except (
            http.client.IncompleteRead,
            URLError,
            TimeoutError,
            ConnectionError,
            gzip.BadGzipFile,
        ) as error:
            last_error = error
            print(f"  ! falha lendo {url.rsplit('/', 1)[-1]} (tentativa {attempt + 1}): {error}")
            sleep(2**attempt)
    raise RuntimeError(f"Falha ao baixar {url} após {retries} tentativas: {last_error}")


def fetch_year(year: int, url_open: UrlOpen = _default_url_open) -> YearData:
    propositions = _read_json(PROPOSITIONS_URL.format(year=year), url_open)
    authors = _read_json(AUTHORS_URL.format(year=year), url_open)
    themes = _read_json(THEMES_URL.format(year=year), url_open)
    return propositions, authors, themes


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build per-deputy legislative output data.")
    parser.add_argument(
        "--years",
        type=int,
        nargs="+",
        default=CURRENT_LEGISLATURE_YEARS,
        help="Anos da legislatura a agregar (default: 2023–2026).",
    )
    parser.add_argument("--output", default="data/legislative.json", help="Output JSON.")
    parser.add_argument(
        "--propositions-dir",
        default="data/propositions",
        help="Diretório dos arquivos por deputado com a lista completa de proposições.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    years_data = []
    for year in args.years:
        print(f"Baixando proposições e autores de {year}…")
        years_data.append(fetch_year(year))
    records = build_legislative_records(years_data)
    written = write_proposition_files(records, args.propositions_dir)
    print(f"Wrote {written} per-deputy proposition files to {args.propositions_dir}")
    payload = build_payload(records, list(args.years))
    write_json(Path(args.output), payload)
    print(f"Wrote legislative output for {payload['count']} deputies to {args.output}")


if __name__ == "__main__":
    main()
