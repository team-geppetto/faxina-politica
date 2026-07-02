from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path

from poligrafo_politico.io import read_json, write_json

COMPENSATION_YEAR = 2026
MONTHLY_GROSS_SALARY = 46366.19
MONTHLY_OFFICE_STAFF_BUDGET_LIMIT = 125000.00
MONTHLY_HOUSING_ALLOWANCE_LIMIT = 4253.00
START_END_MANDATE_ALLOWANCE_EVENTS_PER_TERM = 2

SOURCE_NOTES = {
    "salary": (
        "Subsídio mensal bruto configurado para 2026; revisar quando houver "
        "novo ato normativo."
    ),
    "office_staff_budget": (
        "Verba de gabinete é limite para pagamento de secretários parlamentares; "
        "não é salário pessoal do deputado."
    ),
    "housing": (
        "Auxílio-moradia é limite potencial para quem não usa imóvel funcional; "
        "valor efetivo individual não é inferido aqui."
    ),
    "ceap": (
        "CEAP é reembolso indenizatório apurado a partir das despesas extraídas "
        "da API Dados Abertos da Câmara. Os valores 'anual_projected' e o custo "
        "público anual são uma PROJEÇÃO para 12 meses a partir do gasto nos meses "
        "completos do ano corrente (year_to_date_reimbursed é o acumulado parcial)."
    ),
    "mandate_allowance": (
        "Ajuda de custo é eventual, no início e no fim do mandato, no valor do subsídio."
    ),
}


def calculate_ceap_usage(
    expenses: list[dict],
    months: list[int] | None = None,
    year: int | None = None,
) -> dict[int, float]:
    totals: dict[int, float] = defaultdict(float)
    allowed = set(months) if months is not None else None

    for expense in expenses:
        if allowed is not None:
            month = expense.get("month")
            if month is None or int(month) not in allowed:
                continue
            if year is not None and int(expense.get("year", year) or year) != year:
                continue
        totals[int(expense["deputy_id"])] += float(expense.get("net_value") or 0)

    return {deputy_id: round(total, 2) for deputy_id, total in totals.items()}


def completed_months(expenses: list[dict], year: int) -> list[int]:
    """Meses do ano-base com dados, descartando o último se for claramente parcial.

    Os dados do ano corrente são acumulados (YTD): o mês mais recente costuma vir
    incompleto. Se o volume de lançamentos do último mês for < 50% da mediana dos
    demais, ele é excluído para a projeção anual não ser puxada para baixo.
    """
    counts: Counter[int] = Counter()
    for expense in expenses:
        month = expense.get("month")
        if month is None:
            continue
        if int(expense.get("year", year) or year) != year:
            continue
        counts[int(month)] += 1

    if not counts:
        return []

    months = sorted(counts)
    if len(months) >= 2:
        last = months[-1]
        rest = sorted(counts[m] for m in months if m != last)
        median = rest[len(rest) // 2]
        if median > 0 and counts[last] < 0.5 * median:
            months = months[:-1]
    return months


def build_compensation_records(
    deputies: list[dict],
    expenses: list[dict],
    year: int,
    office_monthly_limit: float = MONTHLY_OFFICE_STAFF_BUDGET_LIMIT,
    housing_monthly_limit: float = MONTHLY_HOUSING_ALLOWANCE_LIMIT,
) -> list[dict]:
    ytd_usage = calculate_ceap_usage(expenses)
    months = completed_months(expenses, year)
    months_considered = len(months) if months else 12
    # Base para projeção: só meses completos; sem info de mês, cai para o YTD ÷ 12.
    complete_usage = (
        calculate_ceap_usage(expenses, months=months, year=year) if months else ytd_usage
    )
    records = []

    for deputy in deputies:
        deputy_id = int(deputy["id"])
        ceap_ytd = ytd_usage.get(deputy_id, 0.0)
        ceap_complete = complete_usage.get(deputy_id, 0.0)
        ceap_monthly = round(ceap_complete / months_considered, 2)
        ceap_annual_projected = round(ceap_complete / months_considered * 12, 2)
        salary_annual = round(MONTHLY_GROSS_SALARY * 12, 2)
        office_budget_annual_limit = round(office_monthly_limit * 12, 2)
        housing_annual_limit = round(housing_monthly_limit * 12, 2)
        mandate_allowance_total = round(
            MONTHLY_GROSS_SALARY * START_END_MANDATE_ALLOWANCE_EVENTS_PER_TERM,
            2,
        )

        records.append(
            {
                "deputy_id": deputy_id,
                "name": deputy.get("name"),
                "party": deputy.get("party"),
                "state": deputy.get("state"),
                "year": year,
                "salary": {
                    "monthly_gross": MONTHLY_GROSS_SALARY,
                    "annual_gross": salary_annual,
                    "classification": "personal_income",
                },
                "office_staff_budget": {
                    "monthly_limit": MONTHLY_OFFICE_STAFF_BUDGET_LIMIT,
                    "annual_limit": office_budget_annual_limit,
                    "classification": "staff_payroll_budget_not_personal_income",
                },
                "housing_allowance": {
                    "monthly_limit": MONTHLY_HOUSING_ALLOWANCE_LIMIT,
                    "annual_limit": housing_annual_limit,
                    "classification": "conditional_personal_reimbursement",
                    "actual_value_known": False,
                },
                "mandate_allowance": {
                    "per_event_value": MONTHLY_GROSS_SALARY,
                    "events_per_term": START_END_MANDATE_ALLOWANCE_EVENTS_PER_TERM,
                    "term_total_limit": mandate_allowance_total,
                    "classification": "eventual_personal_income",
                },
                "ceap": {
                    "year_to_date_reimbursed": ceap_ytd,
                    "months_considered": months_considered,
                    "monthly_average_reimbursed": ceap_monthly,
                    "annual_projected": ceap_annual_projected,
                    "classification": "parliamentary_activity_reimbursement",
                },
                "estimated_public_cost": {
                    "basis": "annual_projection",
                    "annual_salary_plus_ceap_projected": round(
                        salary_annual + ceap_annual_projected, 2
                    ),
                    "annual_max_with_office_and_housing": round(
                        salary_annual
                        + ceap_annual_projected
                        + office_budget_annual_limit
                        + housing_annual_limit,
                        2,
                    ),
                },
            }
        )

    return records


def build_payload(
    deputies: list[dict],
    expenses: list[dict],
    year: int,
    office_monthly_limit: float = MONTHLY_OFFICE_STAFF_BUDGET_LIMIT,
    housing_monthly_limit: float = MONTHLY_HOUSING_ALLOWANCE_LIMIT,
) -> dict:
    records = build_compensation_records(
        deputies, expenses, year, office_monthly_limit, housing_monthly_limit
    )
    return {
        "source": "configured_public_benefit_rules_and_camara_ceap",
        "generated_at": datetime.now(UTC).isoformat(),
        "year": year,
        "count": len(records),
        "source_notes": SOURCE_NOTES,
        "records": records,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build deputy compensation and benefits data.")
    parser.add_argument(
        "--deputies",
        default="data/deputies_enriched.json",
        help="Input enriched deputies JSON.",
    )
    parser.add_argument("--expenses", default="data/expenses.json", help="Input expenses JSON.")
    parser.add_argument(
        "--output",
        default="data/compensation.json",
        help="Output compensation JSON.",
    )
    parser.add_argument("--year", type=int, default=COMPENSATION_YEAR, help="Reference year.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    deputies_payload = read_json(Path(args.deputies))
    expenses_payload = read_json(Path(args.expenses))
    payload = build_payload(
        deputies_payload["deputies"],
        expenses_payload["expenses"],
        year=args.year,
    )
    write_json(Path(args.output), payload)
    print(f"Wrote compensation data for {payload['count']} deputies to {args.output}")


if __name__ == "__main__":
    main()
