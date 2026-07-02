from __future__ import annotations

from poligrafo_politico.recess_analysis import (
    build_recess_periods,
    build_spending_only_payload,
    classify_recess_signal,
    is_date_in_periods,
    sum_recess_expenses,
)


def test_build_recess_periods_respects_analysis_end_date() -> None:
    periods = build_recess_periods(2026, analysis_end_date="2026-06-16")

    assert periods == [
        {
            "label": "summer_recess_continuation",
            "start_date": "2026-01-01",
            "end_date": "2026-02-01",
        }
    ]


def test_is_date_in_periods_matches_document_date_prefix() -> None:
    periods = build_recess_periods(2026)

    assert is_date_in_periods("2026-01-15T00:00:00", periods)
    assert is_date_in_periods("2026-07-18", periods)
    assert not is_date_in_periods("2026-03-01T00:00:00", periods)


def test_sum_recess_expenses_splits_recess_and_non_recess() -> None:
    periods = build_recess_periods(2026, analysis_end_date="2026-06-16")
    summary = sum_recess_expenses(
        [
            {"deputy_id": 1, "document_date": "2026-01-10T00:00:00", "net_value": 100},
            {"deputy_id": 1, "document_date": "2026-03-10T00:00:00", "net_value": 300},
        ],
        periods,
    )

    assert summary[1]["recess_expenses"] == 100
    assert summary[1]["non_recess_expenses"] == 300
    assert summary[1]["recess_expense_share"] == 0.25


def test_classify_recess_signal() -> None:
    assert classify_recess_signal(0, 0) == "no_recess_spending"
    assert classify_recess_signal(100, 0) == "spending_without_recorded_activity"
    assert classify_recess_signal(25000, 2) == "high_spending_per_recorded_activity"
    assert classify_recess_signal(100, 2) == "spending_with_recorded_activity"


def test_build_spending_only_payload_has_no_activity_correlation() -> None:
    deputies = [
        {"id": 1, "name": "Ana", "party": "ABC", "state": "SP"},
        {"id": 2, "name": "Bruno", "party": "ABC", "state": "RJ"},
    ]
    expenses = [
        {"deputy_id": 1, "document_date": "2026-01-10", "net_value": 100},
        {"deputy_id": 1, "document_date": "2026-03-10", "net_value": 300},
        # Bruno sem despesas no recorte -> registro com zeros.
    ]
    payload = build_spending_only_payload(
        deputies, expenses, year=2026, analysis_end_date="2026-06-16"
    )
    records = {r["deputy_id"]: r for r in payload["records"]}

    assert records[1]["recess_expenses"] == 100
    assert records[1]["recess_activity_count"] == 0
    assert records[1]["recess_signal"] == "spending_activity_unavailable"
    assert records[2]["recess_expenses"] == 0
    assert records[2]["recess_signal"] == "no_recess_spending"
    assert payload["summary"]["total_recess_expenses"] == 100
