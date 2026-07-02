from __future__ import annotations

from poligrafo_politico.emendas import build_payload, normalize_name, parse_brl


def test_parse_brl_handles_brazilian_format() -> None:
    assert parse_brl("8.000,00") == 8000.0
    assert parse_brl("1.234.567,89") == 1234567.89
    assert parse_brl("") == 0.0
    assert parse_brl(None) == 0.0
    assert parse_brl("lixo") == 0.0


def test_normalize_name_strips_accents_and_annotations() -> None:
    assert normalize_name("ACÁCIO FAVACHO") == "ACACIO FAVACHO"
    assert normalize_name("Rodrigo da Zaeli (EX-PARLAMENTAR ...)") == "RODRIGO DA ZAELI"
    assert normalize_name("  José   Silva ") == "JOSE SILVA"


def test_build_payload_aggregates_individual_emendas_by_deputy() -> None:
    deputies = [{"id": 1, "name": "Acácio Favacho"}, {"id": 2, "name": "Maria Silva"}]
    emendas = [
        {
            "tipoEmenda": "Emenda Individual - Transferências",
            "nomeAutor": "ACÁCIO FAVACHO",
            "funcao": "Saúde",
            "valorEmpenhado": "10.000,00",
            "valorPago": "8.000,00",
        },
        {
            "tipoEmenda": "Emenda Individual",
            "nomeAutor": "Acácio Favacho (algo)",
            "funcao": "Saúde",
            "valorEmpenhado": "5.000,00",
            "valorPago": "5.000,00",
        },
        # Emenda de bancada → ignorada.
        {"tipoEmenda": "Emenda de Bancada", "nomeAutor": "ACÁCIO FAVACHO", "valorPago": "100,00"},
        # Autor não é deputado da base → ignorada.
        {"tipoEmenda": "Emenda Individual", "nomeAutor": "FULANO DE TAL", "valorPago": "9,00"},
    ]
    payload = build_payload(emendas, deputies, 2025)

    assert payload["year"] == 2025
    assert payload["matched_emenda_count"] == 2
    assert payload["total_emenda_count"] == 4
    by_id = {r["deputy_id"]: r for r in payload["records"]}
    assert by_id[1]["emendas_count"] == 2
    assert by_id[1]["valor_empenhado"] == 15000.0
    assert by_id[1]["valor_pago"] == 13000.0
    assert by_id[1]["top_funcoes"] == ["Saúde"]
    assert 2 not in by_id  # Maria Silva não teve emendas
