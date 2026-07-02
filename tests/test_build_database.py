from __future__ import annotations

from poligrafo_politico.build_database import (
    MAX_COST_PENALTY,
    MAX_PRODUCTIVITY_PENALTY,
    build_database,
    build_sanction_evidence,
    build_supplier_concentration,
    calculate_cost_penalty,
    calculate_incoherence_penalty,
    calculate_inefficiency_penalty,
    calculate_integrity_score,
    calculate_legal_penalty,
    calculate_productivity_penalty,
    calculate_sanction_penalty,
    percentile_ranks,
)
from poligrafo_politico.expenses_aggregate import (
    aggregate_expenses,
    concentration_from_aggregate,
    sanction_evidence_from_aggregate,
)


def test_percentile_ranks_uses_mid_rank_for_ties() -> None:
    ranks = percentile_ranks({1: 10.0, 2: 20.0, 3: 30.0})
    assert ranks[1] < ranks[2] < ranks[3]
    assert ranks[2] == 0.5  # mediana
    tied = percentile_ranks({1: 5.0, 2: 5.0})
    assert tied[1] == tied[2] == 0.5


def test_cost_and_productivity_penalties() -> None:
    # Custo: quanto mais alto o percentil, maior a dedução.
    assert calculate_cost_penalty(1.0) == MAX_COST_PENALTY
    assert calculate_cost_penalty(0.0) == 0
    assert calculate_cost_penalty(0.5) == round(0.5 * MAX_COST_PENALTY)
    # Produção: percentil alto = pouca dedução; baixo = muita; sem dado = neutro.
    assert calculate_productivity_penalty(1.0) == 0
    assert calculate_productivity_penalty(0.0) == MAX_PRODUCTIVITY_PENALTY
    assert calculate_productivity_penalty(None) == 0


def test_sanction_penalty_caps() -> None:
    assert calculate_sanction_penalty(0) == 0
    assert calculate_sanction_penalty(1) == 100
    assert calculate_sanction_penalty(5) == 100  # cap


def test_pillar_penalties_respect_sample_floor_and_caps() -> None:
    small_sample = {"has_sufficient_sample": False, "absence_rate": 0.9, "party_divergence_rate": 1}
    assert calculate_inefficiency_penalty(small_sample) == 0
    assert calculate_incoherence_penalty(small_sample) == 0

    assert calculate_inefficiency_penalty(
        {"has_sufficient_sample": True, "absence_rate": 0.15}
    ) == 0
    enough = {"has_sufficient_sample": True, "absence_rate": 0.5, "party_divergence_rate": 0.2}
    # (0.5 - 0.15) / 0.85 * 120 ≈ 49
    assert calculate_inefficiency_penalty(enough) == 49
    assert calculate_incoherence_penalty(enough) == 16  # 0.2 * 80

    assert calculate_legal_penalty({"legal_penalty": 999}) == 150  # cap
    assert calculate_integrity_score(250, 200, 100, 150, 120, 80) == 100
    assert calculate_integrity_score(100, 0, 0, 0, 0, 0) == 900


def _fiscal(deputy_id: int, expenses: float, ratio: float) -> dict:
    return {
        "deputy_id": deputy_id,
        "year": 2026,
        "total_net_expenses": expenses,
        "overall_average_ratio": ratio,
        "state_average_ratio": ratio,
        "party_average_ratio": ratio,
    }


def test_expensive_unproductive_scores_lower_than_cheap_productive() -> None:
    payload = build_database(
        {
            "deputies": [
                {"id": 1, "name": "Caro", "party": "ABC", "state": "SP"},
                {"id": 2, "name": "Barato", "party": "XYZ", "state": "RJ"},
            ]
        },
        {
            "year": 2026,
            "expense_count": 2,
            "overall_average_net_expenses": 100,
            "state_average_net_expenses": {"SP": 100, "RJ": 100},
            "party_average_net_expenses": {"ABC": 100, "XYZ": 100},
            "deputies": [_fiscal(1, 300, 3.0), _fiscal(2, 50, 0.5)],
        },
        {"expenses": [{"deputy_id": 1, "supplier_tax_id": "a", "net_value": 300}]},
        {"status": "ok", "sanctions": []},
        {
            "records": [
                {
                    "deputy_id": 1,
                    "estimated_public_cost": {"annual_max_with_office_and_housing": 3_000_000},
                    "ceap": {"annual_projected": 1_000_000},
                },
                {
                    "deputy_id": 2,
                    "estimated_public_cost": {"annual_max_with_office_and_housing": 2_100_000},
                    "ceap": {"annual_projected": 100_000},
                },
            ]
        },
        {
            "records": [
                {"deputy_id": 1, "productivity_index": 50},
                {"deputy_id": 2, "productivity_index": 900},
            ]
        },
    )

    caro = payload["deputies"][0]["score"]
    barato = payload["deputies"][1]["score"]
    # O deputado caro e improdutivo deve ter MENOS integridade.
    assert caro["integrity"] < barato["integrity"]
    # Custo absoluto e produção entram no score.
    assert caro["cost_penalty"] > barato["cost_penalty"]
    assert caro["productivity_penalty"] > barato["productivity_penalty"]
    for score in (caro, barato):
        assert 100 <= score["integrity"] <= 1000
    assert payload["summary"]["max_cost_penalty"] == MAX_COST_PENALTY
    assert payload["rankings"]["highest_cost_penalty"][0]["deputy_id"] == 1
    assert payload["rankings"]["lowest_productivity"][0]["deputy_id"] == 1


def test_missing_legislative_record_is_neutral_not_max_penalty() -> None:
    """FEAT-24: 'sem dado' de produção (ex.: suplente sem autoria na base) deve ser
    neutro (penalidade 0, percentil None), e não a penalidade máxima de produção."""
    payload = build_database(
        {
            "deputies": [
                {"id": 1, "name": "Produtivo", "party": "ABC", "state": "SP"},
                {"id": 2, "name": "Pouco produz", "party": "ABC", "state": "SP"},
                {"id": 3, "name": "Suplente s/ dado", "party": "XYZ", "state": "RJ"},
            ]
        },
        {
            "year": 2026,
            "expense_count": 0,
            "overall_average_net_expenses": 100,
            "state_average_net_expenses": {"SP": 100, "RJ": 100},
            "party_average_net_expenses": {"ABC": 100, "XYZ": 100},
            "deputies": [_fiscal(1, 100, 1.0), _fiscal(2, 100, 1.0), _fiscal(3, 100, 1.0)],
        },
        {"expenses": []},
        {"status": "ok", "sanctions": []},
        {"records": []},
        {"records": []},
        legislative_payload={
            "years": [2023],
            "records": [
                {"deputy_id": 1, "output_index": 90},
                {"deputy_id": 2, "output_index": 1},
                # Deputado 3 ausente de propósito → "sem dado".
            ],
        },
    )

    by_id = {d["id"]: d["score"] for d in payload["deputies"]}
    # Quem tem dado e produz pouco é penalizado; quem produz muito, pouco/nada.
    assert by_id[2]["productivity_penalty"] > by_id[1]["productivity_penalty"]
    # Sem registro legislativo → neutro: nada de penalidade, percentil None.
    assert by_id[3]["productivity_penalty"] == 0
    assert by_id[3]["productivity_percentile"] is None
    # E não deve ser o "pior" produtor (esse posto é do 2, que tem dado).
    assert payload["rankings"]["lowest_productivity"][0]["deputy_id"] == 2


def test_build_supplier_concentration_finds_top_supplier() -> None:
    concentration = build_supplier_concentration(
        [
            {"deputy_id": 1, "supplier_tax_id": "a", "net_value": 75},
            {"deputy_id": 1, "supplier_tax_id": "b", "net_value": 25},
            {"deputy_id": 2, "supplier_tax_id": "c", "net_value": 40},
        ]
    )

    assert concentration[1]["top_supplier_key"] == "a"
    assert concentration[1]["top_supplier_share"] == 0.75
    assert concentration[2]["top_supplier_share"] == 1.0


def test_build_sanction_evidence_groups_expenses_by_deputy_supplier() -> None:
    evidence = build_sanction_evidence(
        [
            {
                "deputy_id": 1,
                "supplier_tax_id": "12.345.678/0001-90",
                "supplier_name": "Empresa A",
                "net_value": 100,
            },
            {
                "deputy_id": 1,
                "supplier_tax_id": "12345678000190",
                "supplier_name": "Empresa A",
                "net_value": 50,
            },
        ],
        [{"source": "CEIS", "sanctioned_tax_id": "12345678000190"}],
    )

    assert evidence[1][0]["supplier_tax_id"] == "12345678000190"
    assert evidence[1][0]["document_count"] == 2
    assert evidence[1][0]["total_net_expenses"] == 150


def test_aggregate_matches_raw_concentration_and_evidence() -> None:
    """FEAT-33: o agregado reproduz exatamente as funções que leem o expenses bruto."""
    expenses = [
        {"deputy_id": 1, "supplier_tax_id": "12.345.678/0001-90", "net_value": 100},
        {"deputy_id": 1, "supplier_tax_id": "12345678000190", "net_value": 50},
        {"deputy_id": 1, "supplier_tax_id": "999", "supplier_name": "B", "net_value": 30},
        {"deputy_id": 2, "supplier_name": "Sem CNPJ", "net_value": 40},
    ]
    sanctions = [{"source": "CEIS", "sanctioned_tax_id": "12345678000190"}]
    aggregate = aggregate_expenses(expenses)

    assert concentration_from_aggregate(aggregate) == build_supplier_concentration(expenses)
    assert sanction_evidence_from_aggregate(aggregate, sanctions) == build_sanction_evidence(
        expenses, sanctions
    )


def test_build_database_aggregate_equivalent_to_raw() -> None:
    deputies = {
        "deputies": [
            {"id": 1, "name": "A", "party": "P", "state": "SP"},
            {"id": 2, "name": "B", "party": "Q", "state": "RJ"},
        ]
    }
    fiscal = {
        "year": 2026,
        "expense_count": 3,
        "overall_average_net_expenses": 100,
        "state_average_net_expenses": {"SP": 100, "RJ": 100},
        "party_average_net_expenses": {"P": 100, "Q": 100},
        "deputies": [_fiscal(1, 300, 3.0), _fiscal(2, 50, 0.5)],
    }
    expenses = {
        "expenses": [
            {"deputy_id": 1, "supplier_tax_id": "12345678000190", "net_value": 300},
            {"deputy_id": 2, "supplier_tax_id": "98765432000110", "net_value": 50},
        ]
    }
    sanctions = {
        "status": "ok",
        "sanctions": [{"source": "CEIS", "sanctioned_tax_id": "12345678000190"}],
    }

    from_raw = build_database(deputies, fiscal, expenses, sanctions)
    from_agg = build_database(
        deputies,
        fiscal,
        None,
        sanctions,
        expenses_aggregate_payload=aggregate_expenses(expenses["expenses"]),
    )
    # Tudo idêntico exceto o carimbo de tempo.
    from_raw["generated_at"] = from_agg["generated_at"] = "x"
    assert from_raw == from_agg


def test_build_database_applies_sanction_evidence_penalty() -> None:
    payload = build_database(
        {"deputies": [{"id": 1, "name": "Ana", "party": "ABC", "state": "SP"}]},
        {
            "year": 2026,
            "expense_count": 1,
            "overall_average_net_expenses": 100,
            "state_average_net_expenses": {"SP": 100},
            "party_average_net_expenses": {"ABC": 100},
            "deputies": [_fiscal(1, 100, 1.0)],
        },
        {
            "expenses": [
                {
                    "deputy_id": 1,
                    "supplier_tax_id": "12345678000190",
                    "supplier_name": "Empresa A",
                    "net_value": 100,
                }
            ]
        },
        {
            "status": "ok",
            "sanctions": [
                {
                    "source": "CEIS",
                    "sanctioned_tax_id": "12345678000190",
                    "sanction_type": "Inidônea",
                }
            ],
        },
    )

    deputy = payload["deputies"][0]
    assert deputy["score"]["sanction_penalty"] == 100
    assert deputy["score"]["sanctioned_supplier_penalty"] == 100
    assert deputy["fiscal"]["sanctioned_supplier_count"] == 1
    assert deputy["fiscal"]["sanction_evidence"][0]["supplier_name"] == "Empresa A"
