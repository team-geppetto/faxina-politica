"""Perfil do Presidente (FEAT-36 — Executivo): factual, sem score.

O Presidente não tem CEAP/CEAPS (cota pessoal) nem votações nominais — e é um único
titular (n=1), sem pares para normalizar por percentil. Diferente dos deputados e
senadores, este perfil é **factual**: elegibilidade no TSE (camada eleitoral, FEAT-04),
subsídio público (mesmo valor/fonte de `compensation.MONTHLY_GROSS_SALARY` — o Decreto
Legislativo nº 172/2022 iguala o subsídio de Presidente/Vice/Deputados/Ministros ao
teto do STF) e **Medidas Provisórias** — a única espécie legislativa exclusiva do
Executivo, com desfecho rastreável pelos mesmos arquivos em massa de `legislative.py`
(`tipoAutor == "Órgão do Poder Executivo"`).
"""

from __future__ import annotations

import argparse
import json
import time
from collections import defaultdict
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from poligrafo_politico.io import read_json, write_json
from poligrafo_politico.legislative import (
    CURRENT_LEGISLATURE_YEARS,
    PROPOSITION_PAGE_URL,
    YearData,
    classify_outcome,
    fetch_year,
)

UrlOpen = Callable[..., Any]

# Mesmo valor/fonte de compensation.MONTHLY_GROSS_SALARY: Decreto Legislativo nº 172/2022
# iguala o subsídio de Presidente, Vice-Presidente, Deputados Federais e Ministros de
# Estado ao teto remuneratório dos ministros do STF.
PRESIDENT_MONTHLY_SALARY = 46366.19
SALARY_SOURCE_NOTE = (
    "Decreto Legislativo nº 172/2022 iguala o subsídio do Presidente ao teto "
    "remuneratório dos ministros do STF — o mesmo valor de Deputados Federais e "
    "Ministros de Estado (não é coincidência; é o mesmo número por lei)."
)

# Medidas Provisórias são de iniciativa exclusiva do Presidente da República.
EXECUTIVE_AUTHOR_TYPE = "Órgão do Poder Executivo"
MPV_TYPE = "MPV"


def _prop_id_from_uri(uri: str) -> int | None:
    tail = (uri or "").rstrip("/").rsplit("/", 1)[-1]
    return int(tail) if tail.isdigit() else None


def build_executive_output(years_data: list[YearData]) -> dict:
    """Produção do Executivo (Medidas Provisórias) — desfecho e lista completa.

    Mesma varredura de `legislative.build_legislative_records`, mas com autoria
    filtrada para `tipoAutor == "Órgão do Poder Executivo"` e agregada num único
    registro (não por deputado) — só o Presidente pode emitir MPs.
    """
    prop_index: dict[int, dict] = {}
    theme_index: dict[int, list[str]] = defaultdict(list)
    for propositions, _authors, themes in years_data:
        for prop in propositions:
            prop_id = prop.get("id")
            if prop_id is None or prop.get("siglaTipo") != MPV_TYPE:
                continue
            status = prop.get("ultimoStatus") or {}
            prop_index[int(prop_id)] = {
                "type": prop.get("siglaTipo"),
                "outcome": classify_outcome(status.get("descricaoSituacao")),
                "numero": prop.get("numero"),
                "ano": prop.get("ano"),
                "ementa": prop.get("ementa"),
            }
        for entry in themes:
            prop_id = _prop_id_from_uri(entry.get("uriProposicao", ""))
            theme = entry.get("tema")
            if prop_id is not None and theme:
                theme_index[prop_id].append(theme)

    outcomes: dict[str, int] = defaultdict(int)
    propositions_out: list[dict] = []
    seen_ids: set[int] = set()
    for _propositions, authors, _themes in years_data:
        for author in authors:
            if author.get("tipoAutor") != EXECUTIVE_AUTHOR_TYPE:
                continue
            prop_id = author.get("idProposicao")
            if prop_id is None:
                continue
            prop_id = int(prop_id)
            info = prop_index.get(prop_id)
            if not info or prop_id in seen_ids:
                continue
            seen_ids.add(prop_id)
            outcomes[info["outcome"]] += 1
            themes = theme_index.get(prop_id, [])
            propositions_out.append(
                {
                    "id": prop_id,
                    "type": info["type"],
                    "numero": info.get("numero"),
                    "ano": info.get("ano"),
                    "ementa": info.get("ementa"),
                    "theme": themes[0] if themes else None,
                    "outcome": info["outcome"],
                    "url": PROPOSITION_PAGE_URL.format(id=prop_id),
                }
            )

    propositions_out.sort(
        key=lambda prop: (prop.get("ano") or 0, prop.get("id") or 0), reverse=True
    )
    return {
        "issued": len(propositions_out),
        "became_law": outcomes.get("became_law", 0),
        "archived": outcomes.get("archived", 0),
        "rejected": outcomes.get("rejected", 0),
        "withdrawn": outcomes.get("withdrawn", 0),
        "pending": outcomes.get("pending", 0),
        "propositions": propositions_out,
    }


def load_tse_profile(electoral_dir: str | Path, year: int) -> dict | None:
    """Perfil do Presidente eleito, extraído do shard da camada eleitoral (FEAT-04 Fase 2)."""
    path = Path(electoral_dir) / str(year) / "presidente" / "BR.json"
    if not path.exists():
        return None
    shard = read_json(path)
    for candidate in shard.get("candidates", []):
        if str(candidate.get("election_result") or "").strip().upper().startswith("ELEITO"):
            return candidate
    return None


# Foto oficial do candidato — API DivulgaCandContas do TSE (não confundir com o CDN de
# arquivos em massa `cdn.tse.jus.br`, que é geobloqueado fora do Brasil; este endpoint
# respondeu normalmente de fora do país, validado ao vivo nesta sessão).
DIVULGACAND_BASE_URL = "https://divulgacandcontas.tse.jus.br/divulga/rest/v1"
# Id da "Eleição Geral Federal 2022" no DivulgaCandContas (via GET /eleicao/ordinarias).
PRESIDENT_ELECTION_ID = 2040602022


def fetch_candidate_detail(
    sq_candidato: str | int,
    year: int = 2022,
    election_id: int = PRESIDENT_ELECTION_ID,
    url_open: UrlOpen = urlopen,
    timeout: float = 20.0,
) -> dict:
    """Detalhe do candidato (inclui `fotoUrl`) na API DivulgaCandContas do TSE."""
    url = (
        f"{DIVULGACAND_BASE_URL}/candidatura/buscar/{year}/BR/{election_id}/"
        f"candidato/{sq_candidato}"
    )
    headers = {"Accept": "application/json", "User-Agent": "poligrafo-politico/0.1"}
    with url_open(Request(url, headers=headers), timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def download_president_photo(
    sq_candidato: str | int,
    dest: str | Path,
    year: int = 2022,
    election_id: int = PRESIDENT_ELECTION_ID,
    url_open: UrlOpen = urlopen,
    sleep: Callable[[float], None] = time.sleep,
    max_retries: int = 3,
    force: bool = False,
) -> bool:
    """Baixa a foto oficial do candidato eleito. Retorna True se a foto foi salva."""
    dest = Path(dest)
    if dest.exists() and not force:
        return True

    detail = fetch_candidate_detail(
        sq_candidato, year=year, election_id=election_id, url_open=url_open
    )
    photo_url = detail.get("fotoUrl")
    if not photo_url:
        return False

    headers = {"User-Agent": "poligrafo-politico/0.1"}
    for attempt in range(max_retries + 1):
        try:
            with url_open(Request(photo_url, headers=headers), timeout=20.0) as response:
                data = response.read()
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            return True
        except (TimeoutError, URLError, HTTPError):
            if attempt >= max_retries:
                raise
            sleep(2.0 * (2**attempt))
    return False


def build_payload(
    executive_output: dict,
    tse_profile: dict | None,
    tse_year: int,
    years: list[int],
) -> dict:
    return {
        "source": "camara_dados_abertos_arquivos + tse_consulta_cand + subsidio_publico",
        "generated_at": datetime.now(UTC).isoformat(),
        "term_years": years,
        "profile": {
            "name": (tse_profile or {}).get("name"),
            "ballot_name": (tse_profile or {}).get("ballot_name"),
            "party": (tse_profile or {}).get("party"),
            "state": (tse_profile or {}).get("state"),
            "candidacy_status": (tse_profile or {}).get("candidacy_status"),
            "election_result": (tse_profile or {}).get("election_result"),
            "election_year": tse_year,
        },
        "compensation": {
            "monthly_salary": PRESIDENT_MONTHLY_SALARY,
            "source_note": SALARY_SOURCE_NOTE,
        },
        "executive_production": executive_output,
        "methodology": {
            "scope": (
                "Perfil FACTUAL, sem score/percentil — o Presidente é um único titular "
                "(n=1), sem pares para normalizar, e não tem CEAP/CEAPS nem votações "
                "nominais (não vota em plenário)."
            ),
            "executive_production": (
                "Medidas Provisórias (MPs) são de iniciativa exclusiva do Presidente — "
                "único sinal de produção legislativa comparável ao dos deputados, com o "
                "mesmo rastreio de desfecho (arquivos em massa da Câmara)."
            ),
            "eligibility": (
                "Situação da candidatura (APTO/INAPTO) do TSE consulta_cand — fato, sem "
                "rótulo de mérito, mesma camada eleitoral usada para os demais cargos."
            ),
        },
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build the President's factual profile.")
    parser.add_argument("--output", default="data/president.json", help="Output JSON path.")
    parser.add_argument(
        "--electoral-dir",
        default="data/electoral",
        help="Diretório da camada eleitoral (FEAT-04 Fase 2).",
    )
    parser.add_argument("--tse-year", type=int, default=2022, help="Eleição de referência (TSE).")
    parser.add_argument(
        "--years",
        type=int,
        nargs="+",
        default=CURRENT_LEGISLATURE_YEARS,
        help="Anos do mandato a agregar (default: 2023–2026).",
    )
    parser.add_argument(
        "--photo-path",
        default="data/photos/president.jpg",
        help="Onde salvar a foto oficial do candidato eleito (DivulgaCandContas/TSE).",
    )
    parser.add_argument(
        "--skip-photo",
        action="store_true",
        help="Não tenta baixar a foto (só o perfil factual).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    tse_profile = load_tse_profile(args.electoral_dir, args.tse_year)
    years_data = [fetch_year(year) for year in args.years]
    executive_output = build_executive_output(years_data)
    payload = build_payload(executive_output, tse_profile, args.tse_year, args.years)
    write_json(Path(args.output), payload)
    print(
        f"Wrote president profile: {executive_output['issued']} MPs "
        f"({executive_output['became_law']} viraram lei) -> {args.output}"
    )

    if not args.skip_photo and tse_profile and tse_profile.get("sq_candidate"):
        try:
            saved = download_president_photo(
                tse_profile["sq_candidate"], args.photo_path, year=args.tse_year
            )
            print(f"President photo: {'saved' if saved else 'unavailable'} -> {args.photo_path}")
        except Exception as error:  # foto é complementar; não derruba o perfil
            print(f"President photo skipped: {error}")


if __name__ == "__main__":
    main()
