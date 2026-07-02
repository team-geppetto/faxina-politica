from __future__ import annotations

from poligrafo_politico.fiscal_baseline import calculate_fiscal_baseline


def test_calculate_fiscal_baseline_groups_by_state_and_party() -> None:
    deputies = [
        {"id": 1, "name": "Ana", "party": "ABC", "state": "SP"},
        {"id": 2, "name": "Bruno", "party": "ABC", "state": "SP"},
        {"id": 3, "name": "Carla", "party": "XYZ", "state": "RJ"},
    ]
    expenses = [
        {"deputy_id": 1, "net_value": 100.0},
        {"deputy_id": 1, "net_value": 50.0},
        {"deputy_id": 2, "net_value": 50.0},
    ]

    baseline = calculate_fiscal_baseline(deputies, expenses, year=2026)

    assert baseline["deputy_count"] == 3
    assert baseline["expense_count"] == 3
    assert baseline["overall_average_net_expenses"] == 66.67
    assert baseline["state_average_net_expenses"]["SP"] == 100.0
    assert baseline["party_average_net_expenses"]["ABC"] == 100.0
    assert baseline["deputies"][0]["total_net_expenses"] == 150.0
    assert baseline["deputies"][2]["total_net_expenses"] == 0.0
