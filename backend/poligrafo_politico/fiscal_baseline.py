from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from statistics import mean

from poligrafo_politico.io import read_json, write_json


def money(value: float) -> float:
    return round(value, 2)


def build_deputy_index(deputies: list[dict]) -> dict[int, dict]:
    return {int(deputy["id"]): deputy for deputy in deputies}


def calculate_fiscal_baseline(deputies: list[dict], expenses: list[dict], year: int) -> dict:
    deputy_index = build_deputy_index(deputies)
    totals_by_deputy: dict[int, float] = defaultdict(float)

    for expense in expenses:
        deputy_id = int(expense["deputy_id"])
        totals_by_deputy[deputy_id] += float(expense.get("net_value") or 0)

    records = []
    for deputy_id, deputy in deputy_index.items():
        total = totals_by_deputy.get(deputy_id, 0.0)
        records.append(
            {
                "deputy_id": deputy_id,
                "name": deputy.get("name"),
                "party": deputy.get("party"),
                "state": deputy.get("state"),
                "year": year,
                "total_net_expenses": money(total),
            }
        )

    overall_average = mean(record["total_net_expenses"] for record in records) if records else 0
    state_averages = group_average(records, "state")
    party_averages = group_average(records, "party")

    for record in records:
        record["overall_average_ratio"] = ratio(
            record["total_net_expenses"],
            overall_average,
        )
        record["state_average_ratio"] = ratio(
            record["total_net_expenses"],
            state_averages.get(record["state"], 0),
        )
        record["party_average_ratio"] = ratio(
            record["total_net_expenses"],
            party_averages.get(record["party"], 0),
        )

    return {
        "source": "camara_dados_abertos",
        "generated_at": datetime.now(UTC).isoformat(),
        "year": year,
        "deputy_count": len(records),
        "expense_count": len(expenses),
        "overall_average_net_expenses": money(overall_average),
        "state_average_net_expenses": state_averages,
        "party_average_net_expenses": party_averages,
        "deputies": records,
    }


def group_average(records: list[dict], key: str) -> dict[str, float]:
    groups: dict[str, list[float]] = defaultdict(list)

    for record in records:
        group_key = record.get(key)
        if group_key:
            groups[str(group_key)].append(float(record["total_net_expenses"]))

    return {group_key: money(mean(values)) for group_key, values in sorted(groups.items())}


def ratio(value: float, average: float) -> float | None:
    if average == 0:
        return None

    return round(value / average, 4)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Calculate fiscal expense baseline.")
    parser.add_argument(
        "--deputies",
        default="data/deputies_enriched.json",
        help="Input deputies JSON.",
    )
    parser.add_argument("--expenses", default="data/expenses.json", help="Input expenses JSON.")
    parser.add_argument(
        "--output",
        default="data/fiscal_baseline.json",
        help="Output fiscal baseline JSON.",
    )
    parser.add_argument("--year", type=int, default=None, help="Override baseline year.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    deputies_payload = read_json(Path(args.deputies))
    expenses_payload = read_json(Path(args.expenses))
    year = args.year or int(expenses_payload["year"])
    payload = calculate_fiscal_baseline(
        deputies_payload["deputies"],
        expenses_payload["expenses"],
        year=year,
    )
    write_json(Path(args.output), payload)
    print(f"Wrote fiscal baseline for {payload['deputy_count']} deputies to {args.output}")


if __name__ == "__main__":
    main()

