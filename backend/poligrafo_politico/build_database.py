from __future__ import annotations

import argparse
import bisect
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

from poligrafo_politico.expenses_aggregate import (
    aggregate_expenses,
    concentration_from_aggregate,
    sanction_evidence_from_aggregate,
)
from poligrafo_politico.io import read_json, write_json
from poligrafo_politico.portal_transparencia import only_digits

DATABASE_VERSION = "0.3.0"

# --- Score Fase 1 (FEAT-20): "custo × entrega para a sociedade" ---------------
# O score começa em 1000 e desconta por pilar. Dois pilares são normalizados por
# PERCENTIL entre os pares (espalha a distribuição em vez de empilhar perto de 1000):
#   - Custo ao contribuinte (absoluto): quanto o deputado custa, não só o desvio.
#   - Baixa produção (mérito invertido): pouca entrega legislativa vs. os pares.
# Pesos transparentes e configuráveis (expostos na aba Metodologia).
MAX_COST_PENALTY = 250
MAX_PRODUCTIVITY_PENALTY = 200
MAX_INEFFICIENCY_PENALTY = 120
MAX_INCOHERENCE_PENALTY = 80
MAX_LEGAL_PENALTY = 150
MAX_SANCTION_PENALTY = 100
SANCTION_PENALTY_PER_SUPPLIER = 100
# Compatibilidade: "fiscal" agora = custo + sanção (usado em rankings/UI legados).
MAX_FISCAL_PENALTY = MAX_COST_PENALTY + MAX_SANCTION_PENALTY

# A baseline level of missed nominal votes is normal (justified absences, travel,
# committee duties). Only absences above this tolerance are penalised, scaled so
# that 100% absence still maps to the full penalty.
INEFFICIENCY_TOLERANCE = 0.15


def percentile_ranks(values: dict[int, float]) -> dict[int, float]:
    """Percentil [0,1] de cada valor entre os pares (mid-rank p/ empates)."""
    if not values:
        return {}
    ordered = sorted(values.values())
    n = len(ordered)
    ranks: dict[int, float] = {}
    for key, value in values.items():
        less = bisect.bisect_left(ordered, value)
        equal = bisect.bisect_right(ordered, value) - less
        ranks[key] = (less + 0.5 * equal) / n
    return ranks


def scaled_penalty(rate: float, tolerance: float, max_penalty: int) -> int:
    """Penalty that ignores `rate` up to `tolerance`, then scales to `max_penalty`."""
    if rate <= tolerance:
        return 0
    effective = (rate - tolerance) / (1 - tolerance)
    return min(max_penalty, round(effective * max_penalty))


def calculate_cost_penalty(cost_percentile: float) -> int:
    """Custo absoluto ao contribuinte: quanto mais caro vs. os pares, maior a dedução."""
    return round(max(0.0, min(1.0, cost_percentile)) * MAX_COST_PENALTY)


def calculate_productivity_penalty(productivity_percentile: float | None) -> int:
    """Baixa produção legislativa: pune quem entrega pouco vs. os pares.

    Sem dado de produtividade -> neutro (0), para não punir lacuna de dados.
    """
    if productivity_percentile is None:
        return 0
    pct = max(0.0, min(1.0, productivity_percentile))
    return round((1 - pct) * MAX_PRODUCTIVITY_PENALTY)


def calculate_sanction_penalty(sanctioned_supplier_count: int) -> int:
    return min(MAX_SANCTION_PENALTY, sanctioned_supplier_count * SANCTION_PENALTY_PER_SUPPLIER)


def calculate_inefficiency_penalty(voting: dict) -> int:
    """Penalty from nominal-vote absences (proxy for plenary non-attendance)."""
    if not voting or not voting.get("has_sufficient_sample"):
        return 0
    absence_rate = voting.get("absence_rate")
    if absence_rate is None:
        return 0
    return scaled_penalty(absence_rate, INEFFICIENCY_TOLERANCE, MAX_INEFFICIENCY_PENALTY)


def calculate_incoherence_penalty(voting: dict) -> int:
    """Penalty from divergence between the deputy's vote and the party orientation."""
    if not voting or not voting.get("has_sufficient_sample"):
        return 0
    divergence_rate = voting.get("party_divergence_rate")
    if divergence_rate is None:
        return 0
    return min(MAX_INCOHERENCE_PENALTY, round(divergence_rate * MAX_INCOHERENCE_PENALTY))


def calculate_legal_penalty(legal: dict) -> int:
    return min(MAX_LEGAL_PENALTY, int(legal.get("legal_penalty", 0)) if legal else 0)


def calculate_integrity_score(*penalties: int) -> int:
    return max(0, 1000 - sum(penalties))


def deputy_public_cost(compensation: dict) -> float:
    """Custo público anual estimado (projeção) do deputado, para o pilar de custo."""
    epc = (compensation or {}).get("estimated_public_cost") or {}
    ceap = (compensation or {}).get("ceap") or {}
    return float(
        epc.get("annual_max_with_office_and_housing")
        or epc.get("annual_salary_plus_ceap_projected")
        or ceap.get("annual_projected")
        or 0
    )


def build_supplier_concentration(expenses: list[dict]) -> dict[int, dict]:
    totals_by_deputy: dict[int, float] = defaultdict(float)
    totals_by_supplier: dict[int, dict[str, float]] = defaultdict(lambda: defaultdict(float))

    for expense in expenses:
        deputy_id = int(expense["deputy_id"])
        net_value = float(expense.get("net_value") or 0)
        supplier_key = expense.get("supplier_tax_id") or expense.get("supplier_name") or "unknown"
        totals_by_deputy[deputy_id] += net_value
        totals_by_supplier[deputy_id][str(supplier_key)] += net_value

    concentration: dict[int, dict] = {}
    for deputy_id, supplier_totals in totals_by_supplier.items():
        top_supplier_key, top_supplier_total = max(
            supplier_totals.items(),
            key=lambda item: item[1],
        )
        total = totals_by_deputy[deputy_id]
        concentration[deputy_id] = {
            "top_supplier_key": top_supplier_key,
            "top_supplier_net_expenses": round(top_supplier_total, 2),
            "top_supplier_share": round(top_supplier_total / total, 4) if total else None,
        }

    return concentration


def build_sanction_evidence(expenses: list[dict], sanctions: list[dict]) -> dict[int, list[dict]]:
    sanctions_by_tax_id: dict[str, list[dict]] = defaultdict(list)
    expenses_by_deputy_supplier: dict[tuple[int, str], dict] = {}

    for sanction in sanctions:
        tax_id = only_digits(sanction.get("sanctioned_tax_id") or sanction.get("queried_tax_id"))
        if tax_id:
            sanctions_by_tax_id[tax_id].append(sanction)

    for expense in expenses:
        supplier_tax_id = only_digits(expense.get("supplier_tax_id"))
        if not supplier_tax_id or supplier_tax_id not in sanctions_by_tax_id:
            continue

        deputy_id = int(expense["deputy_id"])
        key = (deputy_id, supplier_tax_id)
        evidence = expenses_by_deputy_supplier.setdefault(
            key,
            {
                "supplier_tax_id": supplier_tax_id,
                "supplier_name": expense.get("supplier_name"),
                "total_net_expenses": 0.0,
                "document_count": 0,
                "sanctions": sanctions_by_tax_id[supplier_tax_id],
            },
        )
        evidence["total_net_expenses"] += float(expense.get("net_value") or 0)
        evidence["document_count"] += 1

    evidence_by_deputy: dict[int, list[dict]] = defaultdict(list)
    for (deputy_id, _supplier_tax_id), evidence in expenses_by_deputy_supplier.items():
        evidence["total_net_expenses"] = round(evidence["total_net_expenses"], 2)
        evidence_by_deputy[deputy_id].append(evidence)

    return {
        deputy_id: sorted(items, key=lambda item: item["total_net_expenses"], reverse=True)
        for deputy_id, items in evidence_by_deputy.items()
    }


def build_deputy_records(
    deputies: list[dict],
    fiscal_records: list[dict],
    supplier_concentration: dict[int, dict],
    sanction_evidence: dict[int, list[dict]],
    compensation_records: dict[int, dict],
    performance_records: dict[int, dict],
    recess_records: dict[int, dict],
    voting_records: dict[int, dict],
    legal_records: dict[int, dict],
    legislative_records: dict[int, dict] | None = None,
    frentes_records: dict[int, dict] | None = None,
    emendas_records: dict[int, dict] | None = None,
) -> list[dict]:
    frentes_records = frentes_records or {}
    emendas_records = emendas_records or {}
    fiscal_by_id = {int(record["deputy_id"]): record for record in fiscal_records}
    legislative_records = legislative_records or {}
    # Quando há dados de produção legislativa (desfecho das proposições), eles são a
    # base do pilar de produção; senão, cai para o índice de atividade (performance).
    use_legislative = bool(legislative_records)

    # 1ª passada: distribuições entre os pares para normalizar por percentil.
    cost_values: dict[int, float] = {}
    productivity_values: dict[int, float] = {}
    for deputy in deputies:
        deputy_id = int(deputy["id"])
        cost_values[deputy_id] = deputy_public_cost(compensation_records.get(deputy_id, {}))
        if use_legislative:
            # Distingue "sem dado" de "produção zero": quem não tem registro de autoria
            # na legislatura (ex.: suplentes recém-empossados) fica **fora** da
            # distribuição → percentil None → penalidade neutra (0). Um registro presente
            # com output_index 0 seria, sim, produção de fato baixa e entraria na régua.
            record = legislative_records.get(deputy_id)
            if record is not None:
                productivity_values[deputy_id] = float(record.get("output_index", 0))
        else:
            index = (performance_records.get(deputy_id, {}) or {}).get("productivity_index")
            if isinstance(index, (int, float)):
                productivity_values[deputy_id] = float(index)
    cost_percentiles = percentile_ranks(cost_values)
    productivity_percentiles = percentile_ranks(productivity_values)

    records = []

    for deputy in deputies:
        deputy_id = int(deputy["id"])
        fiscal = fiscal_by_id.get(deputy_id, {})
        evidence = sanction_evidence.get(deputy_id, [])
        compensation = compensation_records.get(deputy_id, {})
        performance = performance_records.get(deputy_id, {})
        recess_analysis = recess_records.get(deputy_id, {})
        voting = voting_records.get(deputy_id, {})
        legal = legal_records.get(deputy_id, {})
        legislative = legislative_records.get(deputy_id, {})
        frentes = frentes_records.get(deputy_id, {})
        emendas = emendas_records.get(deputy_id, {})

        cost_percentile = cost_percentiles.get(deputy_id, 0.5)
        productivity_percentile = productivity_percentiles.get(deputy_id)
        cost_penalty = calculate_cost_penalty(cost_percentile)
        productivity_penalty = calculate_productivity_penalty(productivity_percentile)
        sanction_penalty = calculate_sanction_penalty(len(evidence))
        legal_penalty = calculate_legal_penalty(legal)
        inefficiency_penalty = calculate_inefficiency_penalty(voting)
        incoherence_penalty = calculate_incoherence_penalty(voting)
        # "fiscal" = custo + sanção (compatibilidade com rankings/UI legados).
        fiscal_penalty = cost_penalty + sanction_penalty
        total_penalty = (
            cost_penalty
            + productivity_penalty
            + sanction_penalty
            + legal_penalty
            + inefficiency_penalty
            + incoherence_penalty
        )
        integrity_score = calculate_integrity_score(
            cost_penalty,
            productivity_penalty,
            sanction_penalty,
            legal_penalty,
            inefficiency_penalty,
            incoherence_penalty,
        )
        concentration = supplier_concentration.get(deputy_id, {})

        records.append(
            {
                "id": deputy_id,
                "name": deputy.get("name"),
                "civil_name": deputy.get("civil_name"),
                "party": deputy.get("party"),
                "state": deputy.get("state"),
                "photo_url": deputy.get("photo_url"),
                "status": deputy.get("status"),
                "office": deputy.get("office"),
                "social_media": deputy.get("social_media", []),
                "score": {
                    "integrity": integrity_score,
                    "total_penalty": total_penalty,
                    "cost_penalty": cost_penalty,
                    "max_cost_penalty": MAX_COST_PENALTY,
                    "cost_percentile": round(cost_percentile, 4),
                    "productivity_penalty": productivity_penalty,
                    "max_productivity_penalty": MAX_PRODUCTIVITY_PENALTY,
                    "productivity_percentile": (
                        round(productivity_percentile, 4)
                        if productivity_percentile is not None
                        else None
                    ),
                    "sanction_penalty": sanction_penalty,
                    "max_sanction_penalty": MAX_SANCTION_PENALTY,
                    "legal_penalty": legal_penalty,
                    "max_legal_penalty": MAX_LEGAL_PENALTY,
                    "inefficiency_penalty": inefficiency_penalty,
                    "max_inefficiency_penalty": MAX_INEFFICIENCY_PENALTY,
                    "incoherence_penalty": incoherence_penalty,
                    "max_incoherence_penalty": MAX_INCOHERENCE_PENALTY,
                    # Compatibilidade (rankings/cards legados).
                    "fiscal_penalty": fiscal_penalty,
                    "max_fiscal_penalty": MAX_FISCAL_PENALTY,
                    "base_fiscal_penalty": cost_penalty,
                    "sanctioned_supplier_penalty": sanction_penalty,
                },
                "fiscal": {
                    "year": fiscal.get("year"),
                    "total_net_expenses": fiscal.get("total_net_expenses", 0),
                    "overall_average_ratio": fiscal.get("overall_average_ratio"),
                    "state_average_ratio": fiscal.get("state_average_ratio"),
                    "party_average_ratio": fiscal.get("party_average_ratio"),
                    "top_supplier_key": concentration.get("top_supplier_key"),
                    "top_supplier_net_expenses": concentration.get("top_supplier_net_expenses", 0),
                    "top_supplier_share": concentration.get("top_supplier_share"),
                    "sanctioned_supplier_count": len(evidence),
                    "sanction_evidence": evidence,
                },
                "legal": {
                    "status": "matched" if legal.get("matched") else "unmatched",
                    "legal_penalty": legal_penalty,
                    "findings": legal.get("findings", []),
                    "tse_candidate": legal.get("tse_candidate"),
                },
                "voting": {
                    "nominal_voting_count": voting.get("nominal_voting_count"),
                    "votes_cast": voting.get("votes_cast"),
                    "absences": voting.get("absences"),
                    "absence_rate": voting.get("absence_rate"),
                    "participation_rate": voting.get("participation_rate"),
                    "party_divergence_rate": voting.get("party_divergence_rate"),
                    "has_sufficient_sample": voting.get("has_sufficient_sample", False),
                },
                "compensation": compensation,
                "performance": performance,
                "recess_analysis": recess_analysis,
                "legislative": legislative,
                # Frentes parlamentares (FEAT-31) — contagem factual, fora do score. A lista
                # completa (auditável) fica em frentes.json para não inflar o database servido.
                "frentes_count": frentes.get("frentes_count", 0),
                # Emendas parlamentares individuais (FEAT-32) — factual, fora do score.
                "emendas": {
                    "count": emendas.get("emendas_count", 0),
                    "valor_empenhado": emendas.get("valor_empenhado", 0),
                    "valor_pago": emendas.get("valor_pago", 0),
                    "top_funcoes": emendas.get("top_funcoes", []),
                },
            }
        )

    return records


def build_rankings(deputies: list[dict]) -> dict:
    return {
        "highest_total_expenses": rank_deputies(
            deputies,
            key=lambda deputy: deputy["fiscal"]["total_net_expenses"] or 0,
        ),
        "highest_overall_average_ratio": rank_deputies(
            deputies,
            key=lambda deputy: deputy["fiscal"]["overall_average_ratio"] or 0,
        ),
        "highest_supplier_concentration": rank_deputies(
            deputies,
            key=lambda deputy: deputy["fiscal"]["top_supplier_share"] or 0,
        ),
        "highest_fiscal_penalty": rank_deputies(
            deputies,
            key=lambda deputy: deputy["score"]["fiscal_penalty"],
        ),
        "highest_cost_penalty": rank_deputies(
            deputies,
            key=lambda deputy: deputy["score"]["cost_penalty"],
        ),
        "lowest_productivity": rank_deputies(
            deputies,
            key=lambda deputy: deputy["score"]["productivity_penalty"],
        ),
        "highest_productivity_index": rank_deputies(
            deputies,
            key=lambda deputy: deputy.get("performance", {}).get("productivity_index", 0),
        ),
        "highest_recess_expenses": rank_deputies(
            deputies,
            key=lambda deputy: deputy.get("recess_analysis", {}).get("recess_expenses", 0),
        ),
        "highest_recess_spend_per_activity": rank_deputies(
            deputies,
            key=lambda deputy: deputy.get("recess_analysis", {}).get(
                "recess_spend_per_activity",
                0,
            )
            or 0,
        ),
        "lowest_integrity_score": rank_deputies(
            deputies,
            key=lambda deputy: -deputy["score"]["integrity"],
        ),
        "highest_total_penalty": rank_deputies(
            deputies,
            key=lambda deputy: deputy["score"]["total_penalty"],
        ),
        "highest_legal_penalty": rank_deputies(
            deputies,
            key=lambda deputy: deputy["score"]["legal_penalty"],
        ),
        "highest_absence_rate": rank_deputies(
            deputies,
            key=lambda deputy: deputy.get("voting", {}).get("absence_rate") or 0,
        ),
        "highest_party_divergence": rank_deputies(
            deputies,
            key=lambda deputy: deputy.get("voting", {}).get("party_divergence_rate") or 0,
        ),
    }


def rank_deputies(deputies: list[dict], key) -> list[dict]:
    ranked = sorted(deputies, key=key, reverse=True)
    return [
        {
            "rank": index,
            "deputy_id": deputy["id"],
            "name": deputy["name"],
            "party": deputy["party"],
            "state": deputy["state"],
            "integrity_score": deputy["score"]["integrity"],
            "total_penalty": deputy["score"]["total_penalty"],
            "cost_penalty": deputy["score"]["cost_penalty"],
            "productivity_penalty": deputy["score"]["productivity_penalty"],
            "fiscal_penalty": deputy["score"]["fiscal_penalty"],
            "legal_penalty": deputy["score"]["legal_penalty"],
            "inefficiency_penalty": deputy["score"]["inefficiency_penalty"],
            "incoherence_penalty": deputy["score"]["incoherence_penalty"],
            "absence_rate": deputy.get("voting", {}).get("absence_rate"),
            "party_divergence_rate": deputy.get("voting", {}).get("party_divergence_rate"),
            "total_net_expenses": deputy["fiscal"]["total_net_expenses"],
            "overall_average_ratio": deputy["fiscal"]["overall_average_ratio"],
            "top_supplier_share": deputy["fiscal"]["top_supplier_share"],
            "productivity_index": deputy.get("performance", {}).get("productivity_index"),
            "recess_expenses": deputy.get("recess_analysis", {}).get("recess_expenses"),
            "recess_activity_count": deputy.get("recess_analysis", {}).get(
                "recess_activity_count"
            ),
            "recess_signal": deputy.get("recess_analysis", {}).get("recess_signal"),
        }
        for index, deputy in enumerate(ranked, start=1)
    ]


def build_database(
    deputies_payload: dict,
    fiscal_baseline_payload: dict,
    expenses_payload: dict | None = None,
    sanctions_payload: dict | None = None,
    compensation_payload: dict | None = None,
    performance_payload: dict | None = None,
    recess_payload: dict | None = None,
    voting_payload: dict | None = None,
    legal_payload: dict | None = None,
    legislative_payload: dict | None = None,
    expenses_aggregate_payload: dict | None = None,
    frentes_payload: dict | None = None,
    emendas_payload: dict | None = None,
    source: str = "camara_dados_abertos",
) -> dict:
    sanctions_payload = sanctions_payload or {"status": "missing", "sanctions": []}
    frentes_payload = frentes_payload or {"records": [], "catalog": {}}
    frentes_records = {
        int(record["deputy_id"]): record for record in frentes_payload.get("records", [])
    }
    emendas_payload = emendas_payload or {"records": [], "year": None}
    emendas_records = {
        int(record["deputy_id"]): record for record in emendas_payload.get("records", [])
    }
    compensation_payload = compensation_payload or {"records": []}
    performance_payload = performance_payload or {"records": []}
    recess_payload = recess_payload or {"records": [], "summary": {}}
    voting_payload = voting_payload or {"records": [], "summary": {}}
    legal_payload = legal_payload or {"status": "missing", "records": []}
    legislative_payload = legislative_payload or {"records": []}
    legislative_records = {
        int(record["deputy_id"]): record for record in legislative_payload.get("records", [])
    }
    compensation_records = {
        int(record["deputy_id"]): record for record in compensation_payload.get("records", [])
    }
    performance_records = {
        int(record["deputy_id"]): record for record in performance_payload.get("records", [])
    }
    recess_records = {
        int(record["deputy_id"]): record for record in recess_payload.get("records", [])
    }
    voting_records = {
        int(record["deputy_id"]): record for record in voting_payload.get("records", [])
    }
    legal_records = {
        int(record["deputy_id"]): record for record in legal_payload.get("records", [])
    }
    # FEAT-33: deriva concentração e evidências do **agregado** (pequeno). Se só veio o bruto,
    # agrega em memória — resultados idênticos. Evita reler os 53 MB quando o agregado existe.
    if expenses_aggregate_payload is None:
        if expenses_payload is None:
            raise ValueError("build_database requer expenses_payload ou expenses_aggregate_payload")
        expenses_aggregate_payload = aggregate_expenses(expenses_payload["expenses"])
    supplier_concentration = concentration_from_aggregate(expenses_aggregate_payload)
    sanction_evidence = sanction_evidence_from_aggregate(
        expenses_aggregate_payload,
        sanctions_payload.get("sanctions", []),
    )
    deputies = build_deputy_records(
        deputies_payload["deputies"],
        fiscal_baseline_payload["deputies"],
        supplier_concentration,
        sanction_evidence,
        compensation_records,
        performance_records,
        recess_records,
        voting_records,
        legal_records,
        legislative_records,
        frentes_records,
        emendas_records,
    )
    sanctioned_supplier_count = sum(
        len(deputy["fiscal"]["sanction_evidence"]) for deputy in deputies
    )

    return {
        "version": DATABASE_VERSION,
        "generated_at": datetime.now(UTC).isoformat(),
        "source": source,
        "year": fiscal_baseline_payload["year"],
        "emendas_year": emendas_payload.get("year"),
        "summary": {
            "deputy_count": len(deputies),
            "expense_count": fiscal_baseline_payload["expense_count"],
            "overall_average_net_expenses": fiscal_baseline_payload[
                "overall_average_net_expenses"
            ],
            "max_cost_penalty": MAX_COST_PENALTY,
            "max_productivity_penalty": MAX_PRODUCTIVITY_PENALTY,
            "max_sanction_penalty": MAX_SANCTION_PENALTY,
            "max_fiscal_penalty": MAX_FISCAL_PENALTY,
            "max_legal_penalty": MAX_LEGAL_PENALTY,
            "max_inefficiency_penalty": MAX_INEFFICIENCY_PENALTY,
            "max_incoherence_penalty": MAX_INCOHERENCE_PENALTY,
            "sanctions_status": sanctions_payload.get("status", "missing"),
            "sanction_count": len(sanctions_payload.get("sanctions", [])),
            "sanctioned_supplier_count": sanctioned_supplier_count,
            "compensation_count": len(compensation_records),
            "performance_count": len(performance_records),
            "recess_analysis_count": len(recess_records),
            "total_recess_expenses": recess_payload.get("summary", {}).get(
                "total_recess_expenses",
                0,
            ),
            "recess_spending_without_activity_count": recess_payload.get("summary", {}).get(
                "spending_without_recorded_activity_count",
                0,
            ),
            "voting_count": len(voting_records),
            "nominal_voting_count": voting_payload.get("summary", {}).get(
                "nominal_voting_count",
                0,
            ),
            "legal_status": legal_payload.get("status", "missing"),
            "legal_matched_count": legal_payload.get("matched_count", 0),
            "legal_penalized_count": legal_payload.get("penalized_count", 0),
            "legislative_count": len(legislative_records),
            "legislative_years": legislative_payload.get("years", []),
            "production_basis": "legislative_output" if legislative_records else "activity_index",
        },
        "deputies": deputies,
        "rankings": build_rankings(deputies),
        "fiscal_baseline": {
            "state_average_net_expenses": fiscal_baseline_payload[
                "state_average_net_expenses"
            ],
            "party_average_net_expenses": fiscal_baseline_payload[
                "party_average_net_expenses"
            ],
        },
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build frontend database JSON.")
    parser.add_argument(
        "--deputies",
        default="data/deputies_enriched.json",
        help="Input enriched deputies JSON.",
    )
    parser.add_argument(
        "--fiscal-baseline",
        default="data/fiscal_baseline.json",
        help="Input fiscal baseline JSON.",
    )
    parser.add_argument("--expenses", default="data/expenses.json", help="Input expenses JSON.")
    parser.add_argument(
        "--expenses-aggregate",
        default="data/expenses_aggregate.json",
        help="Input pré-agregado das despesas (FEAT-33). Se existir, evita reler o expenses.json.",
    )
    parser.add_argument("--sanctions", default="data/sanctions.json", help="Input sanctions JSON.")
    parser.add_argument(
        "--compensation",
        default="data/compensation.json",
        help="Input compensation JSON.",
    )
    parser.add_argument(
        "--performance",
        default="data/performance.json",
        help="Input performance JSON.",
    )
    parser.add_argument(
        "--recess-analysis",
        default="data/recess_analysis.json",
        help="Input recess analysis JSON.",
    )
    parser.add_argument(
        "--voting-analysis",
        default="data/voting_analysis.json",
        help="Input nominal-voting analysis JSON.",
    )
    parser.add_argument(
        "--legal-analysis",
        default="data/legal_analysis.json",
        help="Input TSE/Ficha Limpa legal analysis JSON.",
    )
    parser.add_argument(
        "--legislative",
        default="data/legislative.json",
        help="Input legislative output JSON (proposições/desfecho).",
    )
    parser.add_argument(
        "--frentes",
        default="data/frentes.json",
        help="Input frentes parlamentares JSON (FEAT-31).",
    )
    parser.add_argument(
        "--emendas",
        default="data/emendas.json",
        help="Input emendas parlamentares JSON (FEAT-32).",
    )
    parser.add_argument("--output", default="data/database.json", help="Output database JSON.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    # FEAT-33: prefere o agregado (pequeno) e evita carregar o expenses.json (53 MB) quando existe.
    aggregate_path = Path(args.expenses_aggregate)
    if aggregate_path.exists():
        expenses_payload = None
        expenses_aggregate_payload = read_json(aggregate_path)
    else:
        expenses_payload = read_json(Path(args.expenses))
        expenses_aggregate_payload = None
    payload = build_database(
        read_json(Path(args.deputies)),
        read_json(Path(args.fiscal_baseline)),
        expenses_payload,
        read_json(Path(args.sanctions)) if Path(args.sanctions).exists() else None,
        read_json(Path(args.compensation)) if Path(args.compensation).exists() else None,
        read_json(Path(args.performance)) if Path(args.performance).exists() else None,
        read_json(Path(args.recess_analysis)) if Path(args.recess_analysis).exists() else None,
        read_json(Path(args.voting_analysis)) if Path(args.voting_analysis).exists() else None,
        read_json(Path(args.legal_analysis)) if Path(args.legal_analysis).exists() else None,
        read_json(Path(args.legislative)) if Path(args.legislative).exists() else None,
        expenses_aggregate_payload=expenses_aggregate_payload,
        frentes_payload=read_json(Path(args.frentes)) if Path(args.frentes).exists() else None,
        emendas_payload=read_json(Path(args.emendas)) if Path(args.emendas).exists() else None,
    )
    write_json(Path(args.output), payload)
    print(f"Wrote database with {len(payload['deputies'])} deputies to {args.output}")


if __name__ == "__main__":
    main()
