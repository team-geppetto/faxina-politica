from __future__ import annotations

from poligrafo_politico.insights import build_payload


def _deputy(did: int, name: str, cost: float, became_law: int, score: int) -> dict:
    return {
        "id": did,
        "name": name,
        "party": "ABC",
        "state": "SP",
        "score": {"integrity": score},
        "compensation": {"estimated_public_cost": {"annual_max_with_office_and_housing": cost}},
        "legislative": {"became_law": became_law},
    }


def test_build_payload_derives_factual_cards() -> None:
    database = {
        "year": 2026,
        "deputies": [
            _deputy(1, "Caro", 3_000_000, 0, 600),
            _deputy(2, "Barato", 1_800_000, 2, 800),
        ],
    }
    payload = build_payload(database, minimum_wage_monthly=1500.0)

    assert payload["minimum_wage_monthly"] == 1500.0
    assert payload["editable"] is True
    cards = {c["id"]: c for c in payload["cards"]}

    # Maior gastão = "Caro".
    assert cards["maior-gastao"]["metric"] == "Caro"
    # Soma de leis = 2.
    assert "2 proposições" in cards["viraram-lei"]["metric"]
    # Score médio = (600+800)/2 = 700.
    assert cards["score-medio"]["metric"] == "700 / 1000"
    # Comparação custo médio (2.4M) vs salário mínimo anual (1500*12=18000) ≈ 133.
    assert "≈ 133 salários mínimos" == cards["custo-vs-salario-minimo"]["metric"]
    # Texto não foi corrompido pela formatação de moeda (frases terminam com ponto).
    assert cards["custo-vs-salario-minimo"]["body"].endswith(".")
    # Cards de benefícios presentes e rotulados.
    assert {"verba-gabinete", "auxilio-moradia", "ajuda-de-custo", "salario-mensal"} <= set(cards)
    assert cards["salario-mensal"]["label"] == "Salário (subsídio)"
