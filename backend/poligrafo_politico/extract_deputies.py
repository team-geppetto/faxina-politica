from __future__ import annotations

import argparse
from datetime import UTC, datetime
from pathlib import Path

from poligrafo_politico.camara import CAMARA_BASE_URL, CamaraClient, HttpConfig
from poligrafo_politico.io import write_json


def build_payload(deputies: list[dict], source_url: str) -> dict:
    return {
        "source": "camara_dados_abertos",
        "source_url": source_url,
        "generated_at": datetime.now(UTC).isoformat(),
        "count": len(deputies),
        "deputies": deputies,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extract current federal deputies from Câmara Dados Abertos."
    )
    parser.add_argument("--output", default="data/deputies.json", help="Output JSON path.")
    parser.add_argument("--page-size", type=int, default=100, help="API page size.")
    parser.add_argument("--base-url", default=CAMARA_BASE_URL, help="Câmara API base URL.")
    parser.add_argument("--timeout", type=float, default=30.0, help="HTTP timeout in seconds.")
    parser.add_argument(
        "--max-retries",
        type=int,
        default=3,
        help="Retry count for transient errors.",
    )
    parser.add_argument(
        "--backoff",
        type=float,
        default=1.0,
        help="Initial exponential backoff seconds.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = HttpConfig(
        timeout_seconds=args.timeout,
        max_retries=args.max_retries,
        backoff_seconds=args.backoff,
    )
    client = CamaraClient(base_url=args.base_url, config=config)
    deputies = client.fetch_deputies(page_size=args.page_size)
    payload = build_payload(deputies, source_url=f"{args.base_url.rstrip('/')}/deputados")
    write_json(Path(args.output), payload)
    print(f"Wrote {len(deputies)} deputies to {args.output}")


if __name__ == "__main__":
    main()
