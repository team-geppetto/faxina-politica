from __future__ import annotations

import argparse
import time
from collections.abc import Callable
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from poligrafo_politico.io import read_json

UrlOpen = Callable[..., object]

# A browser-like UA + no Referer: a direct download isn't subject to the Câmara's
# cross-origin hotlink protection that blocks the frontend's <img> requests.
DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; poligrafo-politico/0.1)",
    "Accept": "image/jpeg,image/*",
}


def fetch_bytes(
    url: str,
    url_open: UrlOpen = urlopen,
    sleep: Callable[[float], None] = time.sleep,
    timeout: float = 30.0,
    max_retries: int = 3,
    backoff_seconds: float = 1.0,
) -> bytes:
    for attempt in range(max_retries + 1):
        try:
            with url_open(Request(url, headers=DEFAULT_HEADERS), timeout=timeout) as response:
                return response.read()
        except (TimeoutError, URLError, HTTPError) as error:
            if attempt >= max_retries:
                raise
            del error
            sleep(backoff_seconds * (2**attempt))
    raise RuntimeError(f"unreachable retry state for {url}")


def download_all(
    deputies: list[dict],
    dest_dir: Path,
    url_open: UrlOpen = urlopen,
    sleep: Callable[[float], None] = time.sleep,
    skip_existing: bool = True,
) -> dict:
    dest_dir.mkdir(parents=True, exist_ok=True)
    saved = skipped = failed = 0

    for index, deputy in enumerate(deputies, start=1):
        deputy_id = deputy.get("id")
        url = deputy.get("photo_url")
        if deputy_id is None or not url:
            failed += 1
            continue

        target = dest_dir / f"{deputy_id}.jpg"
        if skip_existing and target.exists() and target.stat().st_size > 0:
            skipped += 1
            continue

        try:
            data = fetch_bytes(url, url_open=url_open, sleep=sleep)
            target.write_bytes(data)
            saved += 1
        except Exception as error:  # noqa: BLE001 - one bad photo must not abort the batch
            failed += 1
            print(f"  ! falha {deputy_id}: {str(error)[:70]}")

        if index % 50 == 0 or index == len(deputies):
            print(
                f"Photos: {index}/{len(deputies)} "
                f"(salvas {saved}, puladas {skipped}, falhas {failed})"
            )

    return {"saved": saved, "skipped": skipped, "failed": failed, "total": len(deputies)}


def load_deputies(paths: list[str]) -> list[dict]:
    for raw_path in paths:
        path = Path(raw_path)
        if path.exists():
            return read_json(path).get("deputies", [])
    raise FileNotFoundError(f"none of the deputy files exist: {paths}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Download deputy photos for local serving.")
    parser.add_argument(
        "--deputies",
        nargs="+",
        default=["data/deputies_enriched.json", "data/deputies.json"],
        help="Deputy JSON file(s); the first that exists is used.",
    )
    parser.add_argument(
        "--output-dir",
        default="data/photos",
        help="Directory to save <id>.jpg files (served by nginx at /photos).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-download even if a non-empty file already exists.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    deputies = load_deputies(args.deputies)
    stats = download_all(deputies, Path(args.output_dir), skip_existing=not args.force)
    print(
        f"Concluído: {stats['saved']} salvas, {stats['skipped']} puladas, "
        f"{stats['failed']} falhas de {stats['total']} -> {args.output_dir}"
    )


if __name__ == "__main__":
    main()
