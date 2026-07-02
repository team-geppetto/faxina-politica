from __future__ import annotations

import argparse
import os
from datetime import date
from pathlib import Path

from poligrafo_politico.build_database import build_database
from poligrafo_politico.camara import CAMARA_BASE_URL, CamaraClient, HttpConfig
from poligrafo_politico.compensation import build_payload as build_compensation_payload
from poligrafo_politico.electoral import build_index as build_electoral_index
from poligrafo_politico.electoral import build_shards as build_electoral_shards
from poligrafo_politico.electoral import build_skipped_index as build_electoral_skipped
from poligrafo_politico.electoral import write_electoral_files
from poligrafo_politico.emendas import build_payload as build_emendas_payload
from poligrafo_politico.emendas import build_skipped_payload as build_emendas_skipped
from poligrafo_politico.emendas import fetch_all_emendas
from poligrafo_politico.enrich_deputies import build_payload as build_enriched_payload
from poligrafo_politico.enrich_deputies import enrich_deputies
from poligrafo_politico.expenses_aggregate import aggregate_expenses
from poligrafo_politico.extract_deputies import build_payload as build_deputies_payload
from poligrafo_politico.extract_expenses import build_payload as build_expenses_payload
from poligrafo_politico.extract_expenses import extract_expenses
from poligrafo_politico.extract_sanctions import (
    build_payload_from_progress,
    build_skipped_payload,
    extract_sanctions_incremental,
    load_progress,
)
from poligrafo_politico.fiscal_baseline import calculate_fiscal_baseline
from poligrafo_politico.frentes import build_payload as build_frentes_payload
from poligrafo_politico.frentes import extract_frentes
from poligrafo_politico.insights import build_payload as build_insights_payload
from poligrafo_politico.io import read_json, write_json
from poligrafo_politico.legal_analysis import build_payload as build_legal_payload
from poligrafo_politico.legal_analysis import build_skipped_payload as build_legal_skipped_payload
from poligrafo_politico.legislative import (
    CURRENT_LEGISLATURE_YEARS,
    build_legislative_records,
    fetch_year,
    write_proposition_files,
)
from poligrafo_politico.legislative import build_payload as build_legislative_payload
from poligrafo_politico.performance import build_payload as build_performance_payload
from poligrafo_politico.portal_transparencia import (
    PORTAL_BASE_URL,
    PortalConfig,
    PortalTransparenciaClient,
)
from poligrafo_politico.president import (
    build_executive_output,
    download_president_photo,
    load_tse_profile,
)
from poligrafo_politico.president import build_payload as build_president_payload
from poligrafo_politico.recess_analysis import build_payload as build_recess_payload
from poligrafo_politico.tse import (
    TSE_OPEN_DATA_URL,
    download_consulta_cand,
    load_all_candidates,
    load_candidates,
)
from poligrafo_politico.voting_analysis import build_payload as build_voting_payload


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the full local ETL pipeline.")
    parser.add_argument("--year", type=int, default=2026, help="Expense year.")
    parser.add_argument("--workers", type=int, default=4, help="Concurrent Câmara workers.")
    parser.add_argument("--limit", type=int, default=None, help="Optional deputy/supplier limit.")
    parser.add_argument("--data-dir", default="data", help="Output data directory.")
    parser.add_argument("--base-url", default=CAMARA_BASE_URL, help="Câmara API base URL.")
    parser.add_argument(
        "--api-key-env",
        default="PORTAL_TRANSPARENCIA_API_KEY",
        help="Portal da Transparência API key environment variable.",
    )
    parser.add_argument(
        "--tse-csv",
        default=None,
        help=(
            "Path to TSE consulta_cand CSV file/dir/glob for the legal pillar. "
            "Omit to skip it."
        ),
    )
    parser.add_argument(
        "--tse-year",
        type=int,
        default=None,
        help="TSE election year of --tse-csv (e.g. 2022), recorded in the output.",
    )
    parser.add_argument(
        "--use-existing",
        action="store_true",
        help="Reuse existing intermediate JSON files when present.",
    )
    parser.add_argument(
        "--emendas-year",
        type=int,
        default=2025,
        help="Ano das emendas parlamentares (FEAT-32; default 2025, último ano fechado).",
    )
    parser.add_argument(
        "--sanctions-max-seconds",
        type=float,
        default=None,
        help=(
            "Orçamento de tempo da varredura de sanções (retomável). Sem isso, varre até concluir; "
            "útil p/ limitar o run diário do worker e avançar a varredura aos poucos."
        ),
    )
    return parser.parse_args()


def load_or_build(path: Path, use_existing: bool, builder) -> dict:
    if use_existing and path.exists():
        return read_json(path)

    payload = builder()
    write_json(path, payload)
    return payload


def main() -> None:
    args = parse_args()
    data_dir = Path(args.data_dir)
    config = HttpConfig()
    camara_client = CamaraClient(base_url=args.base_url, config=config)

    deputies_path = data_dir / "deputies.json"
    enriched_path = data_dir / "deputies_enriched.json"
    expenses_path = data_dir / "expenses.json"
    baseline_path = data_dir / "fiscal_baseline.json"
    sanctions_path = data_dir / "sanctions.json"
    compensation_path = data_dir / "compensation.json"
    performance_path = data_dir / "performance.json"
    recess_path = data_dir / "recess_analysis.json"
    voting_path = data_dir / "voting_analysis.json"
    legal_path = data_dir / "legal_analysis.json"
    database_path = data_dir / "database.json"

    deputies_payload = load_or_build(
        deputies_path,
        args.use_existing,
        lambda: build_deputies_payload(
            camara_client.fetch_deputies(),
            source_url=f"{args.base_url.rstrip('/')}/deputados",
        ),
    )
    print(f"Deputies: {deputies_payload['count']}")

    enriched_payload = load_or_build(
        enriched_path,
        args.use_existing,
        lambda: build_enriched_payload(
            enrich_deputies(
                camara_client,
                deputies_payload["deputies"],
                limit=args.limit,
                workers=args.workers,
            ),
            source_url=f"{args.base_url.rstrip('/')}/deputados/{{id}}",
        ),
    )
    print(f"Enriched deputies: {enriched_payload['count']}")

    # FEAT-33: as despesas brutas (53 MB) só são lidas/extraídas sob demanda. Quando os
    # intermediários (agregado, baseline, compensação) já existem (--use-existing, caso do
    # worker), o expenses.json nem é carregado.
    expenses_cache: dict[str, dict] = {}

    def get_expenses() -> dict:
        if "payload" not in expenses_cache:
            expenses_cache["payload"] = load_or_build(
                expenses_path,
                args.use_existing,
                lambda: build_expenses_payload(
                    extract_expenses(
                        camara_client,
                        deputies_payload["deputies"],
                        year=args.year,
                        limit=args.limit,
                        workers=args.workers,
                    ),
                    source_url=f"{args.base_url.rstrip('/')}/deputados/{{id}}/despesas",
                    year=args.year,
                ),
            )
            print(f"Expenses: {expenses_cache['payload']['count']}")
        return expenses_cache["payload"]

    # Pré-agrega as despesas por deputado/fornecedor; o build_database consome este artefato
    # pequeno (~4,6 MB) em vez de reler os 53 MB do expenses.json.
    expenses_aggregate_path = data_dir / "expenses_aggregate.json"
    expenses_aggregate_payload = load_or_build(
        expenses_aggregate_path,
        args.use_existing,
        lambda: aggregate_expenses(get_expenses()["expenses"]),
    )
    print(f"Expenses aggregate: {expenses_aggregate_payload['count']} deputies")

    baseline_payload = load_or_build(
        baseline_path,
        args.use_existing,
        lambda: calculate_fiscal_baseline(
            enriched_payload["deputies"],
            get_expenses()["expenses"],
            year=args.year,
        ),
    )
    print(f"Fiscal baseline deputies: {baseline_payload['deputy_count']}")

    compensation_payload = load_or_build(
        compensation_path,
        args.use_existing,
        lambda: build_compensation_payload(
            enriched_payload["deputies"],
            get_expenses()["expenses"],
            year=args.year,
        ),
    )
    print(f"Compensation records: {compensation_payload['count']}")

    performance_payload = load_or_build(
        performance_path,
        args.use_existing,
        lambda: build_performance_payload(
            camara_client,
            enriched_payload["deputies"],
            year=args.year,
            start_date=f"{args.year}-01-01",
            end_date=date.today().isoformat(),
            limit=args.limit,
            workers=args.workers,
        ),
    )
    print(f"Performance records: {performance_payload['count']}")

    recess_payload = load_or_build(
        recess_path,
        args.use_existing,
        lambda: build_recess_payload(
            camara_client,
            enriched_payload["deputies"],
            get_expenses()["expenses"],
            performance_payload["records"],
            year=args.year,
            analysis_end_date=date.today().isoformat(),
            limit=args.limit,
            workers=args.workers,
        ),
    )
    print(f"Recess analysis records: {recess_payload['count']}")

    voting_payload = load_or_build(
        voting_path,
        args.use_existing,
        lambda: build_voting_payload(
            camara_client,
            enriched_payload["deputies"],
            start_date=f"{args.year}-01-01",
            end_date=date.today().isoformat(),
            limit=args.limit,
            workers=args.workers,
            cache_dir=str(data_dir / "voting_cache"),
            votes_output_dir=str(data_dir / "votes"),
        ),
    )
    print(f"Voting analysis records: {voting_payload['count']}")

    def build_legal() -> dict:
        # Prefer an explicit CSV; otherwise auto-download consulta_cand for the year.
        source = args.tse_csv
        if not source and args.tse_year:
            source = str(download_consulta_cand(args.tse_year, str(data_dir / "tse")))
        if not source:
            return build_legal_skipped_payload(
                reason="missing --tse-csv/--tse-year (no TSE consulta_cand configured)",
                deputy_count=len(enriched_payload["deputies"]),
            )
        return build_legal_payload(
            enriched_payload["deputies"],
            load_candidates(source),
            year=args.tse_year,
            source=source,
        )

    legal_payload = load_or_build(legal_path, args.use_existing, build_legal)
    print(f"Legal analysis: {legal_payload['status']} / matched {legal_payload['matched_count']}")

    # FEAT-04 Fase 2 — camada eleitoral (todos os candidatos por cargo/UF, com elegibilidade).
    # Reusa a mesma fonte TSE do pilar legal; grava index + shards (não entra no database.json).
    electoral_dir = data_dir / "electoral" / (str(args.tse_year) if args.tse_year else "unknown")
    electoral_index_path = electoral_dir / "index.json"
    if args.use_existing and electoral_index_path.exists():
        electoral_index = read_json(electoral_index_path)
    else:
        electoral_source = args.tse_csv
        if not electoral_source and args.tse_year:
            electoral_source = str(download_consulta_cand(args.tse_year, str(data_dir / "tse")))
        if not electoral_source:
            electoral_index = build_electoral_skipped("missing --tse-csv/--tse-year")
            write_json(electoral_index_path, electoral_index)
        else:
            electoral_candidates = load_all_candidates(electoral_source)
            electoral_index = build_electoral_index(
                electoral_candidates, year=args.tse_year, source=electoral_source
            )
            write_electoral_files(
                electoral_index, build_electoral_shards(electoral_candidates), electoral_dir
            )
    print(
        f"Electoral layer: {electoral_index['status']} / {electoral_index['candidate_count']} "
        f"candidatos ({electoral_index['inapto_count']} INAPTO)"
    )

    # Perfil factual do Presidente (FEAT-36) — reusa a camada eleitoral acima; sem score
    # (n=1, sem CEAP/CEAPS/votações). Produção = Medidas Provisórias (arquivos em massa).
    president_path = data_dir / "president.json"
    if args.use_existing and president_path.exists():
        president_payload = read_json(president_path)
    else:
        try:
            president_tse_profile = load_tse_profile(str(data_dir / "electoral"), args.tse_year)
            president_years_data = [fetch_year(year) for year in CURRENT_LEGISLATURE_YEARS]
            president_output = build_executive_output(president_years_data)
            president_payload = build_president_payload(
                president_output,
                president_tse_profile,
                args.tse_year,
                list(CURRENT_LEGISLATURE_YEARS),
            )
        except Exception as error:  # rede indisponível → pula graciosamente
            print(f"President profile skipped: {error}")
            president_payload = {
                "status": "skipped",
                "profile": {},
                "executive_production": {"issued": 0, "propositions": []},
            }
        write_json(president_path, president_payload)
    print(
        f"President profile: {president_payload.get('executive_production', {}).get('issued', 0)} "
        "MPs"
    )

    # Foto oficial (DivulgaCandContas/TSE) — arquivo já existente é reusado (a função só
    # baixa uma vez); lê o perfil eleitoral local de novo (leitura em disco, sem rede).
    president_photo_profile = load_tse_profile(str(data_dir / "electoral"), args.tse_year)
    if president_photo_profile and president_photo_profile.get("sq_candidate"):
        try:
            saved = download_president_photo(
                president_photo_profile["sq_candidate"],
                data_dir / "photos" / "president.jpg",
                year=args.tse_year,
            )
            print(f"President photo: {'saved' if saved else 'unavailable'}")
        except Exception as error:  # foto é complementar; não derruba o pipeline
            print(f"President photo skipped: {error}")

    # Lista de fornecedores (CNPJs) vem do **agregado** — evita reler o expenses.json bruto.
    supplier_tax_ids = sorted(
        {
            supplier["tax_id"]
            for record in expenses_aggregate_payload["deputies"]
            for supplier in record["suppliers"]
            if supplier.get("tax_id")
        }
    )
    if args.limit:
        supplier_tax_ids = supplier_tax_ids[: args.limit]
    api_key = os.getenv(args.api_key_env)
    sanctions_progress = data_dir / "cache" / "sanctions" / "progress.jsonl"

    def build_sanctions() -> dict:
        # Varredura **resumível**: avança a partir do checkpoint (retomando entre runs), com
        # orçamento de tempo opcional p/ a janela de madrugada. Sem chave → pula graciosamente.
        if not api_key:
            return build_skipped_payload(
                reason=f"missing environment variable {args.api_key_env}",
                supplier_tax_ids=supplier_tax_ids,
            )
        extract_sanctions_incremental(
            PortalTransparenciaClient(PortalConfig(api_key=api_key)),
            supplier_tax_ids,
            sanctions_progress,
            max_seconds=args.sanctions_max_seconds,
        )
        return build_payload_from_progress(load_progress(sanctions_progress), supplier_tax_ids)

    sanctions_payload = load_or_build(sanctions_path, args.use_existing, build_sanctions)
    print(
        f"Sanctions: {sanctions_payload['status']} / {sanctions_payload['sanction_count']} "
        f"({sanctions_payload.get('queried_supplier_count', 0)}/"
        f"{sanctions_payload['supplier_tax_id_count']} consultados)"
    )

    legislative_path = data_dir / "legislative.json"

    def build_legislative() -> dict:
        try:
            years_data = [fetch_year(year) for year in CURRENT_LEGISLATURE_YEARS]
            records = build_legislative_records(years_data)
            # Arquivos por deputado com a lista COMPLETA de proposições (carregados sob demanda).
            write_proposition_files(records, data_dir / "propositions")
            return build_legislative_payload(records, list(CURRENT_LEGISLATURE_YEARS))
        except Exception as error:  # rede indisponível → pula graciosamente
            print(f"Legislative output skipped: {error}")
            return {"records": [], "years": [], "count": 0, "status": "skipped"}

    legislative_payload = load_or_build(legislative_path, args.use_existing, build_legislative)
    print(f"Legislative output: {legislative_payload.get('count', 0)} deputies")

    frentes_path = data_dir / "frentes.json"

    def build_frentes() -> dict:
        try:
            return build_frentes_payload(
                extract_frentes(
                    camara_client,
                    enriched_payload["deputies"],
                    limit=args.limit,
                    workers=args.workers,
                )
            )
        except Exception as error:  # rede indisponível → pula graciosamente
            print(f"Frentes skipped: {error}")
            return {"records": [], "catalog": {}, "count": 0}

    frentes_payload = load_or_build(frentes_path, args.use_existing, build_frentes)
    print(f"Frentes: {frentes_payload.get('count', 0)} deputies")

    emendas_path = data_dir / "emendas.json"

    def build_emendas() -> dict:
        if not api_key:
            return build_emendas_skipped(
                f"missing environment variable {args.api_key_env}", args.emendas_year
            )
        try:
            rows = fetch_all_emendas(
                PortalTransparenciaClient(PortalConfig(api_key=api_key)), args.emendas_year
            )
            return build_emendas_payload(rows, enriched_payload["deputies"], args.emendas_year)
        except Exception as error:  # noqa: BLE001 - rede/Portal indisponível → pula graciosamente
            print(f"Emendas skipped: {error}")
            return build_emendas_skipped(str(error), args.emendas_year)

    emendas_payload = load_or_build(emendas_path, args.use_existing, build_emendas)
    print(f"Emendas: {emendas_payload.get('count', 0)} deputies")

    database_payload = build_database(
        enriched_payload,
        baseline_payload,
        None,  # FEAT-33: build_database usa o agregado abaixo (não relê os 53 MB).
        sanctions_payload,
        compensation_payload,
        performance_payload,
        recess_payload,
        voting_payload,
        legal_payload,
        legislative_payload,
        expenses_aggregate_payload=expenses_aggregate_payload,
        frentes_payload=frentes_payload,
        emendas_payload=emendas_payload,
    )
    database_payload["source_url"] = {
        "camara": args.base_url,
        "portal_transparencia": PORTAL_BASE_URL,
        "tse": TSE_OPEN_DATA_URL,
    }
    write_json(database_path, database_payload)
    print(f"Database: {len(database_payload['deputies'])} deputies -> {database_path}")

    insights_path = data_dir / "insights.json"
    insights_payload = build_insights_payload(database_payload)
    write_json(insights_path, insights_payload)
    print(f"Insights: {len(insights_payload['cards'])} cards -> {insights_path}")


if __name__ == "__main__":
    main()
