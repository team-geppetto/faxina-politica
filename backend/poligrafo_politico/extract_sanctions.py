from __future__ import annotations

import argparse
import json
import os
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

from poligrafo_politico.io import read_json, write_json
from poligrafo_politico.portal_transparencia import (
    PORTAL_BASE_URL,
    PortalConfig,
    PortalTransparenciaClient,
    PortalTransparenciaError,
    only_digits,
)

# Checkpoint append-only (uma linha JSON por fornecedor consultado com sucesso). A varredura
# completa (14k+ fornecedores) leva horas; o checkpoint permite **retomar** de onde parou —
# inclusive em runs sucessivos na janela de madrugada — sem reconsultar quem já foi feito.
DEFAULT_PROGRESS_PATH = "data/cache/sanctions/progress.jsonl"


def unique_supplier_tax_ids(expenses: list[dict], limit: int | None = None) -> list[str]:
    tax_ids = sorted(
        {
            clean_tax_id
            for expense in expenses
            if (clean_tax_id := only_digits(expense.get("supplier_tax_id")))
        }
    )
    return tax_ids[:limit] if limit else tax_ids


def build_skipped_payload(reason: str, supplier_tax_ids: list[str]) -> dict:
    return {
        "source": "portal_transparencia",
        "generated_at": datetime.now(UTC).isoformat(),
        "status": "skipped",
        "reason": reason,
        "supplier_tax_id_count": len(supplier_tax_ids),
        "sanction_count": 0,
        "sanctions": [],
    }


def extract_sanctions(client: PortalTransparenciaClient, supplier_tax_ids: list[str]) -> list[dict]:
    sanctions: list[dict] = []
    total = len(supplier_tax_ids)
    failures = 0

    for index, supplier_tax_id in enumerate(supplier_tax_ids, start=1):
        try:
            sanctions.extend(client.fetch_sanctions_for_tax_id(supplier_tax_id))
        except PortalTransparenciaError as error:
            # One unreachable supplier must not abort a long (hours-long) sweep.
            failures += 1
            print(f"  ! falha em {supplier_tax_id}: {str(error)[:80]}")
        if index % 200 == 0 or index == total:
            print(
                f"Sanctions progress: {index}/{total} "
                f"({len(sanctions)} achados, {failures} falhas)"
            )

    return sanctions


def build_payload(sanctions: list[dict], supplier_tax_ids: list[str]) -> dict:
    return {
        "source": "portal_transparencia",
        "source_url": PORTAL_BASE_URL,
        "generated_at": datetime.now(UTC).isoformat(),
        "status": "ok",
        "supplier_tax_id_count": len(supplier_tax_ids),
        "queried_supplier_count": len(supplier_tax_ids),
        "sanction_count": len(sanctions),
        "sanctions": sanctions,
    }


def load_progress(progress_path: Path) -> dict[str, list[dict]]:
    """Lê o checkpoint JSONL → {tax_id: sanções}. Tolera a última linha truncada."""
    progress: dict[str, list[dict]] = {}
    if not progress_path.exists():
        return progress
    with progress_path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                # Linha parcial de uma escrita interrompida — ignora; será refeita.
                continue
            tax_id = record.get("tax_id")
            if tax_id is not None:
                progress[str(tax_id)] = record.get("sanctions", [])
    return progress


def _append_progress(handle, tax_id: str, sanctions: list[dict]) -> None:
    handle.write(json.dumps({"tax_id": tax_id, "sanctions": sanctions}, ensure_ascii=False) + "\n")
    handle.flush()
    os.fsync(handle.fileno())


def extract_sanctions_incremental(
    client: PortalTransparenciaClient,
    supplier_tax_ids: list[str],
    progress_path: Path,
    *,
    max_seconds: float | None = None,
    monotonic: Callable[[], float] = time.monotonic,
    log_every: int = 200,
) -> dict:
    """Varre os fornecedores **retomando** do checkpoint; grava cada sucesso em JSONL.

    - Pula quem já está no checkpoint (retomada incremental, inclusive entre execuções).
    - Uma falha de fornecedor **não** é gravada → é reconsultada no próximo run (cura transitórios).
    - ``max_seconds`` impõe um **orçamento de tempo** (ex.: janela de madrugada): ao estourar, para
      graciosamente deixando o progresso salvo para o próximo run.

    Devolve um resumo (`processed`, `failures`, `done_total`, `remaining`, `stopped_reason`).
    """
    progress_path.parent.mkdir(parents=True, exist_ok=True)
    done = load_progress(progress_path)
    pending = [tax_id for tax_id in supplier_tax_ids if tax_id not in done]
    total = len(supplier_tax_ids)
    failures = 0
    processed = 0
    started = monotonic()
    stopped_reason = "completed"

    print(f"Sanctions: {len(done)}/{total} no checkpoint, {len(pending)} pendentes", flush=True)

    with progress_path.open("a", encoding="utf-8") as handle:
        for tax_id in pending:
            if max_seconds is not None and (monotonic() - started) >= max_seconds:
                stopped_reason = "time_budget"
                break
            try:
                sanctions = client.fetch_sanctions_for_tax_id(tax_id)
            except PortalTransparenciaError as error:
                failures += 1
                print(f"  ! falha em {tax_id}: {str(error)[:80]}", flush=True)
                continue
            _append_progress(handle, tax_id, sanctions)
            done[tax_id] = sanctions
            processed += 1
            if processed % log_every == 0:
                elapsed = monotonic() - started
                print(
                    f"Sanctions progress: {len(done)}/{total} ok "
                    f"(+{processed} nesta run, {failures} falhas, {elapsed:.0f}s)",
                    flush=True,
                )

    remaining = total - len(done)
    if remaining == 0:
        stopped_reason = "completed"
    return {
        "processed": processed,
        "failures": failures,
        "done_total": len(done),
        "remaining": remaining,
        "stopped_reason": stopped_reason,
    }


def build_payload_from_progress(
    progress: dict[str, list[dict]], supplier_tax_ids: list[str]
) -> dict:
    """Monta o `sanctions.json` a partir do checkpoint.

    `status` = `ok` quando todos os fornecedores foram consultados; senão `partial`. Só considera
    fornecedores do conjunto atual (gasto pode mudar entre runs) — evita arrastar dado obsoleto.
    """
    sanctions = [
        sanction for tax_id in supplier_tax_ids for sanction in progress.get(tax_id, [])
    ]
    queried = sum(1 for tax_id in supplier_tax_ids if tax_id in progress)
    complete = queried >= len(supplier_tax_ids)
    return {
        "source": "portal_transparencia",
        "source_url": PORTAL_BASE_URL,
        "generated_at": datetime.now(UTC).isoformat(),
        "status": "ok" if complete else "partial",
        "supplier_tax_id_count": len(supplier_tax_ids),
        "queried_supplier_count": queried,
        "sanction_count": len(sanctions),
        "sanctions": sanctions,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extrai sanções CEIS/CNEP/CEPIM com retomada incremental."
    )
    parser.add_argument("--expenses", default="data/expenses.json", help="Input expenses JSON.")
    parser.add_argument("--output", default="data/sanctions.json", help="Output sanctions JSON.")
    parser.add_argument("--limit", type=int, default=None, help="Optional supplier limit.")
    parser.add_argument(
        "--api-key-env",
        default="PORTAL_TRANSPARENCIA_API_KEY",
        help="Environment variable containing the API key.",
    )
    parser.add_argument("--timeout", type=float, default=30.0, help="HTTP timeout in seconds.")
    parser.add_argument(
        "--progress",
        default=DEFAULT_PROGRESS_PATH,
        help="Checkpoint JSONL para retomada incremental.",
    )
    parser.add_argument(
        "--max-seconds",
        type=float,
        default=None,
        help="Orçamento de tempo desta execução (ex.: janela de madrugada). Para e retoma depois.",
    )
    parser.add_argument(
        "--restart",
        action="store_true",
        help="Ignora/zera o checkpoint e varre do zero.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    expenses_payload = read_json(Path(args.expenses))
    supplier_tax_ids = unique_supplier_tax_ids(expenses_payload["expenses"], limit=args.limit)
    api_key = os.getenv(args.api_key_env)

    if not api_key:
        payload = build_skipped_payload(
            reason=f"missing environment variable {args.api_key_env}",
            supplier_tax_ids=supplier_tax_ids,
        )
        write_json(Path(args.output), payload)
        print(f"Skipped sanctions extraction: {payload['reason']}")
        return

    progress_path = Path(args.progress)
    if args.restart and progress_path.exists():
        progress_path.unlink()
        print(f"Checkpoint zerado: {progress_path}")

    client = PortalTransparenciaClient(
        PortalConfig(api_key=api_key, timeout_seconds=args.timeout),
    )
    summary = extract_sanctions_incremental(
        client, supplier_tax_ids, progress_path, max_seconds=args.max_seconds
    )
    payload = build_payload_from_progress(load_progress(progress_path), supplier_tax_ids)
    write_json(Path(args.output), payload)
    queried = summary["done_total"]
    total = payload["supplier_tax_id_count"]
    print(
        f"Sanctions {payload['status']}: {queried}/{total} consultados, "
        f"{payload['sanction_count']} achados, {summary['remaining']} pendentes "
        f"({summary['stopped_reason']}) -> {args.output}"
    )


if __name__ == "__main__":
    main()

