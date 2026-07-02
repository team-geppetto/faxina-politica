from __future__ import annotations

from poligrafo_politico.compensation import (
    MONTHLY_GROSS_SALARY,
    MONTHLY_OFFICE_STAFF_BUDGET_LIMIT,
    build_compensation_records,
    calculate_ceap_usage,
    completed_months,
)


def test_calculate_ceap_usage_groups_expenses_by_deputy() -> None:
    totals = calculate_ceap_usage(
        [
            {"deputy_id": 1, "net_value": 100.10},
            {"deputy_id": 1, "net_value": 25.25},
            {"deputy_id": 2, "net_value": None},
        ]
    )

    assert totals == {1: 125.35, 2: 0.0}


def test_build_compensation_records_distinguishes_income_and_budgets() -> None:
    records = build_compensation_records(
        [{"id": 1, "name": "Ana", "party": "ABC", "state": "SP"}],
        [{"deputy_id": 1, "net_value": 1200.0}],
        year=2026,
    )

    record = records[0]
    assert record["salary"]["monthly_gross"] == MONTHLY_GROSS_SALARY
    assert record["office_staff_budget"]["monthly_limit"] == MONTHLY_OFFICE_STAFF_BUDGET_LIMIT
    assert (
        record["office_staff_budget"]["classification"]
        == "staff_payroll_budget_not_personal_income"
    )
    assert record["ceap"]["year_to_date_reimbursed"] == 1200.0
    # Sem info de mês, a projeção cai para o YTD ÷ 12 × 12 = YTD (557594.28 = salário anual + 1200).
    assert record["estimated_public_cost"]["annual_salary_plus_ceap_projected"] == 557594.28


def test_completed_months_drops_partial_last_month() -> None:
    expenses = [
        {"deputy_id": 1, "net_value": 10.0, "year": 2026, "month": m}
        for m in (1, 2, 3, 4, 5)
        for _ in range(20)
    ]
    expenses.append({"deputy_id": 1, "net_value": 10.0, "year": 2026, "month": 6})  # parcial
    assert completed_months(expenses, 2026) == [1, 2, 3, 4, 5]


def test_build_compensation_records_projects_ceap_to_year() -> None:
    # 5 meses completos (20 × R$ 1000 = R$ 20.000/mês) + junho parcial (R$ 50).
    expenses = [
        {"deputy_id": 1, "net_value": 1000.0, "year": 2026, "month": m}
        for m in (1, 2, 3, 4, 5)
        for _ in range(20)
    ]
    expenses.append({"deputy_id": 1, "net_value": 50.0, "year": 2026, "month": 6})

    records = build_compensation_records(
        [{"id": 1, "name": "Ana", "party": "ABC", "state": "SP"}],
        expenses,
        year=2026,
    )
    ceap = records[0]["ceap"]
    assert ceap["months_considered"] == 5  # junho parcial descartado
    assert ceap["year_to_date_reimbursed"] == 100050.0  # inclui junho parcial
    assert ceap["monthly_average_reimbursed"] == 20000.0  # 100000 / 5
    assert ceap["annual_projected"] == 240000.0  # 20000 × 12
