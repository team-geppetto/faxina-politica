"""Emendas parlamentares individuais por deputado (FEAT-32).

Fonte: Portal da Transparência (`/api-de-dados/emendas`). Agregamos as **emendas individuais** de um
ano por autor, casando o `nomeAutor` ao deputado por **nome normalizado** (sem acento, maiúsculas,
descartando anotações tipo "(EX-PARLAMENTAR …)"). Por deputado: contagem, valores (empenhado,
liquidado, pago) e principais funções (áreas). Informativo, **fora do score**; valores em reais com
rótulo honesto de período (o ano apurado).

Requer `PORTAL_TRANSPARENCIA_API_KEY`. Sem chave, a etapa é pulada graciosamente.
"""

from __future__ import annotations

import argparse
import os
import unicodedata
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path

from poligrafo_politico.io import read_json, write_json
from poligrafo_politico.portal_transparencia import (
    PORTAL_BASE_URL,
    PortalConfig,
    PortalTransparenciaClient,
    PortalTransparenciaError,
)

INDIVIDUAL_PREFIX = "Emenda Individual"


def parse_brl(value: object) -> float:
    """Converte moeda no formato brasileiro ('8.000,00') em float."""
    text = str(value or "").strip()
    if not text:
        return 0.0
    text = text.replace(".", "").replace(",", ".")
    try:
        return float(text)
    except ValueError:
        return 0.0


def normalize_name(name: object) -> str:
    """Nome canônico p/ casamento: sem anotações entre parênteses, sem acento, maiúsculas."""
    text = str(name or "").split("(")[0]
    decomposed = unicodedata.normalize("NFKD", text)
    without_accents = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return " ".join(without_accents.upper().split())


def fetch_all_emendas(
    client: PortalTransparenciaClient,
    year: int,
    max_pages: int = 2000,
) -> list[dict]:
    """Pagina `/api-de-dados/emendas` do ano até esvaziar (ou atingir `max_pages`)."""
    emendas: list[dict] = []
    for page in range(1, max_pages + 1):
        try:
            rows = client.request_json("/api-de-dados/emendas", {"ano": year, "pagina": page})
        except PortalTransparenciaError as error:
            print(f"  ! falha na página {page}: {str(error)[:80]}")
            break
        if not rows:
            break
        emendas.extend(rows)
        if page % 50 == 0:
            print(f"Emendas progress: {page} páginas, {len(emendas)} emendas")
    return emendas


def build_payload(emendas: list[dict], deputies: list[dict], year: int) -> dict:
    """Agrega as emendas individuais por deputado (casamento por nome normalizado)."""
    by_name = {normalize_name(deputy.get("name")): int(deputy["id"]) for deputy in deputies}
    agg: dict[int, dict] = defaultdict(
        lambda: {"count": 0, "empenhado": 0.0, "liquidado": 0.0, "pago": 0.0, "funcoes": Counter()}
    )
    matched = 0
    for emenda in emendas:
        if not str(emenda.get("tipoEmenda") or "").startswith(INDIVIDUAL_PREFIX):
            continue
        deputy_id = by_name.get(normalize_name(emenda.get("nomeAutor")))
        if deputy_id is None:
            continue
        matched += 1
        record = agg[deputy_id]
        record["count"] += 1
        record["empenhado"] += parse_brl(emenda.get("valorEmpenhado"))
        record["liquidado"] += parse_brl(emenda.get("valorLiquidado"))
        record["pago"] += parse_brl(emenda.get("valorPago"))
        funcao = emenda.get("funcao")
        if funcao:
            record["funcoes"][funcao] += 1

    records = []
    for deputy_id in sorted(agg):
        record = agg[deputy_id]
        records.append(
            {
                "deputy_id": deputy_id,
                "emendas_count": record["count"],
                "valor_empenhado": round(record["empenhado"], 2),
                "valor_liquidado": round(record["liquidado"], 2),
                "valor_pago": round(record["pago"], 2),
                "top_funcoes": [funcao for funcao, _ in record["funcoes"].most_common(5)],
            }
        )

    return {
        "source": "portal_transparencia",
        "source_url": f"{PORTAL_BASE_URL}/api-de-dados/emendas",
        "generated_at": datetime.now(UTC).isoformat(),
        "year": year,
        "count": len(records),
        "matched_emenda_count": matched,
        "total_emenda_count": len(emendas),
        "records": records,
    }


def build_skipped_payload(reason: str, year: int) -> dict:
    return {
        "source": "portal_transparencia",
        "generated_at": datetime.now(UTC).isoformat(),
        "status": "skipped",
        "reason": reason,
        "year": year,
        "count": 0,
        "records": [],
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extrai emendas individuais por deputado.")
    parser.add_argument(
        "--deputies", default="data/deputies_enriched.json", help="Input enriched deputies JSON."
    )
    parser.add_argument("--output", default="data/emendas.json", help="Output JSON.")
    parser.add_argument("--year", type=int, default=2025, help="Ano das emendas (default 2025).")
    parser.add_argument(
        "--api-key-env",
        default="PORTAL_TRANSPARENCIA_API_KEY",
        help="Environment variable containing the API key.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    deputies_payload = read_json(Path(args.deputies))
    api_key = os.getenv(args.api_key_env)
    if not api_key:
        payload = build_skipped_payload(f"missing {args.api_key_env}", args.year)
        write_json(Path(args.output), payload)
        print(f"Skipped emendas extraction: {payload['reason']}")
        return

    client = PortalTransparenciaClient(PortalConfig(api_key=api_key))
    emendas = fetch_all_emendas(client, args.year)
    payload = build_payload(emendas, deputies_payload["deputies"], args.year)
    write_json(Path(args.output), payload)
    print(
        f"Emendas {args.year}: {payload['matched_emenda_count']}/{payload['total_emenda_count']} "
        f"casadas em {payload['count']} deputados -> {args.output}"
    )


if __name__ == "__main__":
    main()
