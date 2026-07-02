"""Pré-agregação das despesas (FEAT-33).

O `expenses.json` (53 MB, lançamento a lançamento) é relido inteiro pelo `build_database` só para
derivar dois agregados: **concentração em fornecedor** e **evidências de sanção**. Pré-somar por
`(deputado, fornecedor)` gera um artefato pequeno (`expenses_aggregate.json`) que reproduz os mesmos
resultados **sem carregar os 53 MB**. O bruto é mantido para auditoria.

A agregação preserva exatamente as chaves usadas pelos dois consumidores:
- concentração agrupa pela chave **crua** `supplier_tax_id or supplier_name or "unknown"`;
- evidência de sanção agrupa por `only_digits(supplier_tax_id)`.
O `total_net` por deputado é somado na **ordem do arquivo** (idêntico ao cálculo original).
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

from poligrafo_politico.io import read_json, write_json
from poligrafo_politico.portal_transparencia import only_digits


def aggregate_expenses(expenses: list[dict]) -> dict:
    """Soma as despesas por `(deputado, fornecedor)` num artefato compacto e determinístico."""
    suppliers_by_deputy: dict[int, dict[str, dict]] = defaultdict(dict)
    total_by_deputy: dict[int, float] = defaultdict(float)

    for expense in expenses:
        deputy_id = int(expense["deputy_id"])
        net_value = float(expense.get("net_value") or 0)
        raw_tax_id = expense.get("supplier_tax_id")
        name = expense.get("supplier_name")
        supplier_key = str(raw_tax_id or name or "unknown")

        total_by_deputy[deputy_id] += net_value
        bucket = suppliers_by_deputy[deputy_id]
        entry = bucket.get(supplier_key)
        if entry is None:
            entry = {
                "key": supplier_key,
                "tax_id": only_digits(raw_tax_id),
                "name": name,
                "net": 0.0,
                "docs": 0,
            }
            bucket[supplier_key] = entry
        entry["net"] += net_value
        entry["docs"] += 1

    deputies = [
        {
            "deputy_id": deputy_id,
            "total_net": total_by_deputy[deputy_id],
            "suppliers": list(suppliers_by_deputy[deputy_id].values()),
        }
        for deputy_id in sorted(suppliers_by_deputy)
    ]

    return {
        "source": "camara_dados_abertos",
        "generated_at": datetime.now(UTC).isoformat(),
        "count": len(deputies),
        "deputies": deputies,
    }


def concentration_from_aggregate(aggregate: dict) -> dict[int, dict]:
    """Reproduz `build_database.build_supplier_concentration` a partir do agregado."""
    concentration: dict[int, dict] = {}
    for record in aggregate["deputies"]:
        suppliers = record["suppliers"]
        if not suppliers:
            continue
        top = max(suppliers, key=lambda item: item["net"])
        total = record["total_net"]
        concentration[int(record["deputy_id"])] = {
            "top_supplier_key": top["key"],
            "top_supplier_net_expenses": round(top["net"], 2),
            "top_supplier_share": round(top["net"] / total, 4) if total else None,
        }
    return concentration


def sanction_evidence_from_aggregate(
    aggregate: dict, sanctions: list[dict]
) -> dict[int, list[dict]]:
    """Reproduz `build_database.build_sanction_evidence` a partir do agregado."""
    sanctions_by_tax_id: dict[str, list[dict]] = defaultdict(list)
    for sanction in sanctions:
        tax_id = only_digits(sanction.get("sanctioned_tax_id") or sanction.get("queried_tax_id"))
        if tax_id:
            sanctions_by_tax_id[tax_id].append(sanction)

    evidence_by_deputy: dict[int, list[dict]] = defaultdict(list)
    for record in aggregate["deputies"]:
        deputy_id = int(record["deputy_id"])
        merged: dict[str, dict] = {}
        for supplier in record["suppliers"]:
            tax_id = supplier.get("tax_id") or ""
            if not tax_id or tax_id not in sanctions_by_tax_id:
                continue
            entry = merged.get(tax_id)
            if entry is None:
                entry = {
                    "supplier_tax_id": tax_id,
                    "supplier_name": supplier.get("name"),
                    "total_net_expenses": 0.0,
                    "document_count": 0,
                    "sanctions": sanctions_by_tax_id[tax_id],
                }
                merged[tax_id] = entry
            entry["total_net_expenses"] += float(supplier.get("net") or 0)
            entry["document_count"] += int(supplier.get("docs") or 0)
        for entry in merged.values():
            entry["total_net_expenses"] = round(entry["total_net_expenses"], 2)
        if merged:
            evidence_by_deputy[deputy_id] = sorted(
                merged.values(), key=lambda item: item["total_net_expenses"], reverse=True
            )

    return dict(evidence_by_deputy)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Pré-agrega despesas por deputado/fornecedor.")
    parser.add_argument("--expenses", default="data/expenses.json", help="Input expenses JSON.")
    parser.add_argument(
        "--output", default="data/expenses_aggregate.json", help="Output aggregate JSON."
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    expenses_payload = read_json(Path(args.expenses))
    payload = aggregate_expenses(expenses_payload["expenses"])
    write_json(Path(args.output), payload)
    print(f"Wrote expenses aggregate for {payload['count']} deputies to {args.output}")


if __name__ == "__main__":
    main()
