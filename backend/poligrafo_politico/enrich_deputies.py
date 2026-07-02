from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

from poligrafo_politico.camara import CAMARA_BASE_URL, CamaraClient, HttpConfig
from poligrafo_politico.io import read_json, write_json


def enrich_deputies(
    client: CamaraClient,
    deputies: list[dict],
    limit: int | None = None,
    workers: int = 4,
) -> list[dict]:
    selected_deputies = deputies[:limit] if limit else deputies

    def enrich_deputy(deputy: dict) -> dict:
        detail = client.fetch_deputy_detail(int(deputy["id"]))
        return {**deputy, **detail}

    with ThreadPoolExecutor(max_workers=workers) as executor:
        return list(executor.map(enrich_deputy, selected_deputies))


def build_payload(enriched_deputies: list[dict], source_url: str) -> dict:
    return {
        "source": "camara_dados_abertos",
        "source_url": source_url,
        "generated_at": datetime.now(UTC).isoformat(),
        "count": len(enriched_deputies),
        "deputies": enriched_deputies,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Enrich deputies with individual Câmara profile details."
    )
    parser.add_argument("--input", default="data/deputies.json", help="Input deputies JSON.")
    parser.add_argument(
        "--output",
        default="data/deputies_enriched.json",
        help="Output enriched deputies JSON.",
    )
    parser.add_argument("--base-url", default=CAMARA_BASE_URL, help="Câmara API base URL.")
    parser.add_argument("--timeout", type=float, default=30.0, help="HTTP timeout in seconds.")
    parser.add_argument("--max-retries", type=int, default=3, help="Retry count.")
    parser.add_argument("--backoff", type=float, default=1.0, help="Initial backoff seconds.")
    parser.add_argument("--limit", type=int, default=None, help="Optional limit for local tests.")
    parser.add_argument("--workers", type=int, default=4, help="Concurrent API workers.")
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
    enriched_deputies = enrich_deputies(
        client,
        payload["deputies"],
        limit=args.limit,
        workers=args.workers,
    )
    output_payload = build_payload(
        enriched_deputies,
        source_url=f"{args.base_url.rstrip('/')}/deputados/{{id}}",
    )
    write_json(Path(args.output), output_payload)
    print(f"Wrote {len(enriched_deputies)} enriched deputies to {args.output}")


if __name__ == "__main__":
    main()
