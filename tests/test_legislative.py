from __future__ import annotations

import io
import json

from poligrafo_politico.legislative import (
    BECAME_LAW_BONUS,
    build_legislative_records,
    classify_outcome,
    fetch_year,
)


def test_classify_outcome_maps_situations() -> None:
    assert classify_outcome("Transformado em Norma Jurídica") == "became_law"
    assert classify_outcome("Arquivada") == "archived"
    assert classify_outcome("Rejeitada pela Comissão") == "rejected"
    assert classify_outcome("Retirado pelo(a) Autor(a)") == "withdrawn"
    assert classify_outcome("Aguardando Parecer") == "pending"
    assert classify_outcome("") == "unknown"


def _prop(pid: int, tipo: str, situacao: str, keywords: str = "", ementa: str = "") -> dict:
    return {
        "id": pid,
        "siglaTipo": tipo,
        "keywords": keywords,
        "ementa": ementa,
        "ultimoStatus": {"descricaoSituacao": situacao},
    }


def _author(pid: int, dep: int, proponente: str = "1") -> dict:
    return {
        "idProposicao": pid,
        "idDeputadoAutor": dep,
        "tipoAutor": "Deputado(a)",
        "proponente": proponente,
    }


def _theme(pid: int, tema: str) -> dict:
    return {"uriProposicao": f"https://x/api/v2/proposicoes/{pid}", "tema": tema}


def test_build_legislative_records_aggregates_outcomes_and_themes() -> None:
    propositions = [
        _prop(1, "PL", "Transformado em Norma Jurídica"),
        _prop(2, "PL", "Arquivada"),
        _prop(3, "PEC", "Aguardando Parecer"),
        _prop(4, "REQ", "Aguardando Parecer"),  # tipo não-substantivo -> ignorado
    ]
    authors = [
        _author(1, 100),
        _author(2, 100),
        _author(3, 100),
        _author(4, 100),  # REQ ignorado
        _author(1, 200, proponente="0"),  # coautor não conta
    ]
    themes = [_theme(1, "Saúde"), _theme(2, "Educação"), _theme(3, "Saúde")]

    records = build_legislative_records([(propositions, authors, themes)])
    by_id = {r["deputy_id"]: r for r in records}

    assert set(by_id) == {100}  # 200 só era coautor
    rec = by_id[100]
    assert rec["authored_substantive"] == 3  # PL, PL, PEC (REQ fora)
    assert rec["became_law"] == 1
    assert rec["archived"] == 1
    assert rec["pending"] == 1
    assert rec["output_index"] == 3 + BECAME_LAW_BONUS * 1
    assert rec["top_themes"][0] == "Saúde"  # tema mais frequente (oficial)
    assert {"theme": "Saúde", "count": 2} in rec["themes"]
    # Lista COMPLETA das proposições de autoria, cada uma com o seu desfecho (outcome).
    props = rec["propositions"]
    assert len(props) == rec["authored_substantive"] == 3
    by_pid = {p["id"]: p for p in props}
    assert by_pid[1]["outcome"] == "became_law"
    assert by_pid[1]["theme"] == "Saúde"
    assert "idProposicao=1" in by_pid[1]["url"]
    assert by_pid[2]["outcome"] == "archived"
    assert by_pid[3]["outcome"] == "pending"
    # As listas separadas laws/archived não existem mais no record.
    assert "laws" not in rec


def test_build_legislative_records_counts_self_interest() -> None:
    propositions = [
        _prop(1, "PL", "Arquivada", ementa="Fixa o subsídio dos Deputados Federais"),
        _prop(2, "PL", "Arquivada", keywords="Auxílio-moradia, Parlamentar"),
        _prop(3, "PL", "Arquivada", ementa="Cria subsídio agrícola"),  # não é interesse próprio
    ]
    authors = [_author(1, 100), _author(2, 100), _author(3, 100)]
    records = build_legislative_records([(propositions, authors, [])])
    rec = {r["deputy_id"]: r for r in records}[100]

    assert rec["authored_substantive"] == 3
    assert rec["self_interest_count"] == 2  # subsídio de deputado + auxílio-moradia parlamentar


def test_fetch_year_uses_injected_url_open() -> None:
    props = {"dados": [_prop(1, "PL", "Arquivada")]}
    authors = {"dados": [_author(1, 100)]}
    themes = {"dados": [_theme(1, "Saúde")]}
    calls = []

    def fake_open(url: str):
        calls.append(url)
        if "proposicoesAutores" in url:
            body = authors
        elif "proposicoesTemas" in url:
            body = themes
        else:
            body = props
        return io.BytesIO(json.dumps(body).encode())

    propositions, author_rows, theme_rows = fetch_year(2026, url_open=fake_open)
    assert propositions[0]["id"] == 1
    assert author_rows[0]["idDeputadoAutor"] == 100
    assert theme_rows[0]["tema"] == "Saúde"
    assert any("proposicoes-2026" in c for c in calls)
    assert any("proposicoesAutores-2026" in c for c in calls)
    assert any("proposicoesTemas-2026" in c for c in calls)
