from __future__ import annotations

from poligrafo_politico.self_interest import matches_self_interest


def test_matches_when_privilege_and_parliamentary_cooccur() -> None:
    assert matches_self_interest("Fixa o subsídio mensal dos Deputados Federais")
    assert matches_self_interest("Dispõe sobre o auxílio-moradia de parlamentares")
    assert matches_self_interest("Altera a verba de gabinete dos deputados")


def test_specific_parliamentary_terms_match_alone() -> None:
    # Termos já específicos do Legislativo bastam (contêm "parlamentar").
    assert matches_self_interest("Regula o decoro parlamentar")
    assert matches_self_interest("Trata da imunidade parlamentar")


def test_no_match_without_parliamentary_context() -> None:
    # "subsídio" fora do Legislativo não conta (evita falso positivo).
    assert not matches_self_interest("Cria subsídio agrícola para pequenos produtores")
    assert not matches_self_interest("Imunidade tributária de templos religiosos")
    assert not matches_self_interest("")


def test_accent_and_case_insensitive() -> None:
    assert matches_self_interest("SUBSÍDIO DOS DEPUTADOS")
    assert matches_self_interest("subsidio de deputado")  # sem acento
