"""Pipeline do Senado (FEAT-04/FEAT-36 Fase 1) → data/database_senado.json.

Separado do pipeline federal (`run_pipeline.py`) para evitar regressão. Reaproveita os
builders genéricos (`fiscal_baseline`, `expenses_aggregate`, `compensation`, `legal_analysis`,
`build_database`) alimentando-os com registros de senador no mesmo shape interno. Cada estágio
é gracioso: uma fonte indisponível não derruba o run (gera o que der).
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from poligrafo_politico.build_database import build_database
from poligrafo_politico.compensation import build_payload as build_compensation_payload
from poligrafo_politico.expenses_aggregate import aggregate_expenses
from poligrafo_politico.fiscal_baseline import calculate_fiscal_baseline
from poligrafo_politico.insights import build_payload as build_insights_payload
from poligrafo_politico.io import read_json, write_json
from poligrafo_politico.legal_analysis import build_payload as build_legal_payload
from poligrafo_politico.legal_analysis import build_skipped_payload as build_legal_skipped
from poligrafo_politico.recess_analysis import build_spending_only_payload
from poligrafo_politico.senado import (
    SENATE_MONTHLY_HOUSING_ALLOWANCE,
    SENATE_MONTHLY_OFFICE_BUDGET,
    SenadoClient,
    build_ceaps_expenses,
    build_individual_vote_records,
    build_production_records,
    build_voting_records,
    download_ceaps,
    iter_ceaps_rows,
)
from poligrafo_politico.tse import load_candidates
from poligrafo_politico.voting_analysis import write_deputy_vote_files

SENATOR_POSITION_CODE = 5  # CD_CARGO "Senador" no consulta_cand do TSE.


def fetch_senators_with_detail(client: SenadoClient, workers: int = 4) -> list[dict]:
    """Lista de senadores + detalhe (nascimento/gabinete) mesclado, em paralelo."""
    senators = client.fetch_senators()

    def merge_detail(senator: dict) -> dict:
        try:
            detail = client.fetch_senator_detail(senator["id"])
        except Exception:  # detalhe é complementar; não aborta o run
            detail = {}
        return {
            **senator,
            "birth_date": detail.get("birth_date"),
            "office": detail.get("office") or {},
            "social_media": [],
        }

    with ThreadPoolExecutor(max_workers=workers) as executor:
        return list(executor.map(merge_detail, senators))


def fetch_by_senator(
    client: SenadoClient, senators: list[dict], method: str, workers: int = 4
) -> dict[int, list]:
    """Aplica um método do client (votacoes/autorias) por senador, em paralelo → {id: [..]}."""
    fn = getattr(client, method)

    def one(senator: dict) -> tuple[int, list]:
        try:
            return senator["id"], fn(senator["id"])
        except Exception:
            return senator["id"], []

    with ThreadPoolExecutor(max_workers=workers) as executor:
        return dict(executor.map(one, senators))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the Senate ETL pipeline.")
    parser.add_argument("--data-dir", default="data", help="Output data directory.")
    parser.add_argument("--ceaps-year", type=int, default=2026, help="Ano do CEAPS (cota).")
    parser.add_argument(
        "--voting-start-year", type=int, default=2023, help="Ano inicial das votações."
    )
    parser.add_argument(
        "--tse-csv", default="data/tse", help="Fonte consulta_cand do TSE (cargo=Senador)."
    )
    parser.add_argument("--tse-year", type=int, default=2022, help="Ano da eleição TSE.")
    parser.add_argument("--workers", type=int, default=4, help="Concorrência por senador.")
    parser.add_argument(
        "--use-existing", action="store_true", help="Reusa intermediários de data/senado/."
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    data_dir = Path(args.data_dir)
    senado_dir = data_dir / "senado"
    senado_dir.mkdir(parents=True, exist_ok=True)
    client = SenadoClient()

    senators_path = senado_dir / "senadores.json"
    if args.use_existing and senators_path.exists():
        senators = read_json(senators_path)["senators"]
    else:
        senators = fetch_senators_with_detail(client, workers=args.workers)
        write_json(senators_path, {"count": len(senators), "senators": senators})
    print(f"Senadores: {len(senators)}")

    # CEAPS (cota) → despesas no shape da Câmara → baseline/agregado/compensação.
    ceaps_csv = download_ceaps(args.ceaps_year, senado_dir)
    expenses = build_ceaps_expenses(iter_ceaps_rows(ceaps_csv), senators)
    print(f"CEAPS {args.ceaps_year}: {len(expenses)} lançamentos casados a senadores")
    fiscal_baseline = calculate_fiscal_baseline(senators, expenses, year=args.ceaps_year)
    expenses_aggregate = aggregate_expenses(expenses)
    compensation = build_compensation_payload(
        senators,
        expenses,
        year=args.ceaps_year,
        office_monthly_limit=SENATE_MONTHLY_OFFICE_BUDGET,
        housing_monthly_limit=SENATE_MONTHLY_HOUSING_ALLOWANCE,
    )

    # Gasto durante o recesso (Art. 57) — só o gasto, sem correlação de atividade (a
    # API do Senado não expõe um equivalente a eventos/discursos do mandato atual).
    recess_path = senado_dir / "recess_senado.json"
    if args.use_existing and recess_path.exists():
        recess = read_json(recess_path)
    else:
        recess = build_spending_only_payload(senators, expenses, year=args.ceaps_year)
        write_json(recess_path, recess)
    print(f"Recesso: R$ {recess['summary']['total_recess_expenses']:,.2f} gastos durante o recesso")

    # Votações nominais (faltas), histórico individual de voto e produção (autorias).
    voting_path = senado_dir / "voting_senado.json"
    votes_dir = data_dir / "votes_senado"
    if args.use_existing and voting_path.exists():
        voting = read_json(voting_path)
    else:
        votings_by_id = fetch_by_senator(client, senators, "fetch_senator_votings", args.workers)
        records = build_voting_records(senators, votings_by_id, start_year=args.voting_start_year)
        total_votings = sum(r["nominal_voting_count"] for r in records)
        voting = {"records": records, "summary": {"nominal_voting_count": total_votings}}
        write_json(voting_path, voting)
        individual_records = build_individual_vote_records(
            senators, votings_by_id, start_year=args.voting_start_year
        )
        written = write_deputy_vote_files(individual_records, votes_dir)
        print(f"Histórico de votos individuais: {written} senadores -> {votes_dir}")
    print(f"Votações: {voting['summary']['nominal_voting_count']} votos-senador analisados")

    production_path = senado_dir / "production_senado.json"
    if args.use_existing and production_path.exists():
        production = read_json(production_path)
    else:
        autorias_by_id = fetch_by_senator(
            client, senators, "fetch_senator_authored_matters", args.workers
        )
        records = build_production_records(senators, autorias_by_id)
        production = {"records": records, "years": []}
        write_json(production_path, production)
    print(f"Produção: {sum(r['authored_count'] for r in production['records'])} autorias")

    # Pilar jurídico — elegibilidade TSE (cargo=Senador). Cobertura parcial: o
    # consulta_cand do ano cobre só os senadores eleitos naquele pleito (Senado é renovado
    # em 2 turnos de 4 anos), os demais ficam unmatched.
    tse_source = args.tse_csv if Path(args.tse_csv).exists() else None
    if tse_source:
        candidates = load_candidates(tse_source, position_code=SENATOR_POSITION_CODE)
        legal = build_legal_payload(senators, candidates, year=args.tse_year, source=tse_source)
    else:
        legal = build_legal_skipped("missing TSE consulta_cand", len(senators))
    print(f"Jurídico (TSE Senador): {legal['status']} / matched {legal['matched_count']}")

    # Sanções: reusa a lista CEIS já varrida (CNPJs sancionados); pega senadores que pagaram
    # os mesmos fornecedores. Varredura dedicada do Senado fica para um follow-up.
    sanctions_path = data_dir / "sanctions.json"
    sanctions = read_json(sanctions_path) if sanctions_path.exists() else None

    database = build_database(
        {"deputies": senators},
        fiscal_baseline,
        expenses_payload=None,
        sanctions_payload=sanctions,
        compensation_payload=compensation,
        performance_payload=None,
        recess_payload=recess,
        voting_payload=voting,
        legal_payload=legal,
        legislative_payload=production,
        expenses_aggregate_payload=expenses_aggregate,
        source="senado_dados_abertos",
    )
    output = data_dir / "database_senado.json"
    write_json(output, database)
    print(f"Wrote {output} com {len(database['deputies'])} senadores")

    # Destaques (landing) específicos do Senado — cargo-aware.
    insights = build_insights_payload(
        database, singular="senador", plural="senadores", house="Senado"
    )
    write_json(data_dir / "insights_senado.json", insights)
    print(f"Destaques do Senado: {len(insights['cards'])} cards")


if __name__ == "__main__":
    main()
