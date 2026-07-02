"""Frentes parlamentares por deputado (FEAT-31).

A Câmara expõe `/deputados/{id}/frentes` (frentes que o deputado integra). Frentes são
**autodeclaradas** e **numerosas** (deputados costumam integrar 100–200) — é um dado **factual e
apartidário**, exibido informativamente e **fora do score**.

Para não inflar o `database.json`, guardamos um **catálogo** `id→título` no topo e, por deputado,
apenas a **lista de ids** (+ contagem); o frontend resolve os títulos pelo catálogo.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path

from poligrafo_politico.camara import CAMARA_BASE_URL, CamaraClient, HttpConfig
from poligrafo_politico.io import read_json, write_json


def extract_frentes(
    client: CamaraClient,
    deputies: list[dict],
    limit: int | None = None,
    workers: int = 4,
) -> dict[int, list[dict]]:
    """Busca, em paralelo, as frentes de cada deputado. Uma falha não aborta o run."""
    targets = deputies[:limit] if limit else deputies
    total = len(targets)
    result: dict[int, list[dict]] = {}

    def fetch(deputy: dict) -> tuple[int, list[dict]]:
        deputy_id = int(deputy["id"])
        try:
            # O endpoint /deputados/{id}/frentes NÃO aceita `itens` (HTTP 400) e devolve
            # todas as frentes numa página — sem parâmetros de paginação.
            fronts = client.fetch_deputy_collection(deputy_id, "frentes", {})
        except Exception as error:  # noqa: BLE001 - um deputado inacessível não aborta a varredura
            print(f"  ! falha nas frentes do deputado {deputy_id}: {str(error)[:80]}")
            fronts = []
        return deputy_id, fronts

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {executor.submit(fetch, deputy): deputy for deputy in targets}
        for done, future in enumerate(as_completed(futures), start=1):
            deputy_id, fronts = future.result()
            result[deputy_id] = fronts
            if done % 100 == 0 or done == total:
                print(f"Frentes progress: {done}/{total}")

    return result


def build_payload(deputy_frentes: dict[int, list[dict]]) -> dict:
    """Monta catálogo `id→título` e, por deputado, contagem + ids (ordenados, únicos)."""
    catalog: dict[str, str] = {}
    records = []
    for deputy_id in sorted(deputy_frentes):
        ids: set[int] = set()
        for front in deputy_frentes[deputy_id]:
            front_id = front.get("id")
            if front_id is None:
                continue
            front_id = int(front_id)
            catalog[str(front_id)] = front.get("titulo")
            ids.add(front_id)
        sorted_ids = sorted(ids)
        records.append(
            {
                "deputy_id": deputy_id,
                "frentes_count": len(sorted_ids),
                "frentes": sorted_ids,
            }
        )

    return {
        "source": "camara_dados_abertos",
        "source_url": f"{CAMARA_BASE_URL.rstrip('/')}/deputados/{{id}}/frentes",
        "generated_at": datetime.now(UTC).isoformat(),
        "count": len(records),
        "catalog": catalog,
        "records": records,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extrai as frentes parlamentares por deputado.")
    parser.add_argument(
        "--deputies", default="data/deputies_enriched.json", help="Input enriched deputies JSON."
    )
    parser.add_argument("--output", default="data/frentes.json", help="Output JSON.")
    parser.add_argument("--base-url", default=CAMARA_BASE_URL, help="Câmara API base URL.")
    parser.add_argument("--limit", type=int, default=None, help="Optional deputy limit.")
    parser.add_argument("--workers", type=int, default=4, help="Concurrent API workers.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    deputies_payload = read_json(Path(args.deputies))
    client = CamaraClient(base_url=args.base_url, config=HttpConfig(timeout_seconds=60.0))
    deputy_frentes = extract_frentes(
        client, deputies_payload["deputies"], limit=args.limit, workers=args.workers
    )
    payload = build_payload(deputy_frentes)
    write_json(Path(args.output), payload)
    print(f"Wrote frentes for {payload['count']} deputies ({len(payload['catalog'])} fronts)")


if __name__ == "__main__":
    main()
