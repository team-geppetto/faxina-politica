from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

from poligrafo_politico.camara import CAMARA_BASE_URL, CamaraClient, HttpConfig
from poligrafo_politico.io import read_json, write_json


def extract_expenses(
    client: CamaraClient,
    deputies: list[dict],
    year: int,
    page_size: int = 100,
    limit: int | None = None,
    workers: int = 4,
) -> list[dict]:
    selected_deputies = deputies[:limit] if limit else deputies

    def fetch_deputy_expenses(deputy: dict) -> list[dict]:
        deputy_id = int(deputy["id"])
        return client.fetch_deputy_expenses(
            deputy_id=deputy_id,
            year=year,
            page_size=page_size,
        )

    expenses: list[dict] = []
    with ThreadPoolExecutor(max_workers=workers) as executor:
        for deputy_expenses in executor.map(fetch_deputy_expenses, selected_deputies):
            expenses.extend(deputy_expenses)

    return expenses


def build_payload(expenses: list[dict], source_url: str, year: int) -> dict:
    return {
        "source": "camara_dados_abertos",
        "source_url": source_url,
        "generated_at": datetime.now(UTC).isoformat(),
        "year": year,
        "count": len(expenses),
        "expenses": expenses,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract CEAP expenses from Câmara.")
    parser.add_argument("--input", default="data/deputies.json", help="Input deputies JSON.")
    parser.add_argument("--output", default="data/expenses.json", help="Output expenses JSON.")
    parser.add_argument("--year", type=int, default=datetime.now(UTC).year, help="Expense year.")
    parser.add_argument("--page-size", type=int, default=100, help="API page size.")
    parser.add_argument("--base-url", default=CAMARA_BASE_URL, help="Câmara API base URL.")
    parser.add_argument("--timeout", type=float, default=30.0, help="HTTP timeout in seconds.")
    parser.add_argument("--max-retries", type=int, default=3, help="Retry count.")
    parser.add_argument("--backoff", type=float, default=1.0, help="Initial backoff seconds.")
    parser.add_argument("--limit", type=int, default=None, help="Optional deputy limit.")
    parser.add_argument("--workers", type=int, default=4, help="Concurrent deputy workers.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = HttpConfig(
        timeout_seconds=args.timeout,
        max_retries=args.max_retries,
        backoff_seconds=args.backoff,
    )
    payload = read_json(Path(args.input))
    client = CamaraClient(base_url=args.base_url, config=config)
    expenses = extract_expenses(
        client,
        payload["deputies"],
        year=args.year,
        page_size=args.page_size,
        limit=args.limit,
        workers=args.workers,
    )
    output_payload = build_payload(
        expenses,
        source_url=f"{args.base_url.rstrip('/')}/deputados/{{id}}/despesas",
        year=args.year,
    )
    write_json(Path(args.output), output_payload)
    print(f"Wrote {len(expenses)} expenses to {args.output}")


if __name__ == "__main__":
    main()
