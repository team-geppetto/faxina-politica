from __future__ import annotations

import json
from pathlib import Path

from poligrafo_politico.senado import (
    SenadoClient,
    build_ceaps_expenses,
    build_individual_vote_records,
    build_production_records,
    build_voting_records,
    ceaps_date_to_iso,
    describe_senate_vote,
    iter_ceaps_rows,
    normalize_senator,
    parse_br_money,
)


class FakeResponse:
    def __init__(self, payload: dict) -> None:
        self._body = json.dumps(payload).encode("utf-8")

    def __enter__(self) -> FakeResponse:
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def read(self) -> bytes:
        return self._body


def _senators_envelope() -> dict:
    def parl(code, name, full, party, uf):
        return {
            "IdentificacaoParlamentar": {
                "CodigoParlamentar": code,
                "NomeParlamentar": name,
                "NomeCompletoParlamentar": full,
                "SiglaPartidoParlamentar": party,
                "UfParlamentar": uf,
                "UrlFotoParlamentar": f"http://x/{code}.jpg",
                "EmailParlamentar": "x@y",
            }
        }

    return {
        "ListaParlamentarEmExercicio": {
            "Parlamentares": {
                "Parlamentar": [
                    parl("10", "Alan Rick", "Alan Rick Miranda", "uniao", "AC"),
                    parl("20", "Zenaide Maia", "Zenaide Maia Santos", "psd", "RN"),
                ]
            }
        }
    }


def test_normalize_senator_maps_fields() -> None:
    raw = _senators_envelope()["ListaParlamentarEmExercicio"]["Parlamentares"]["Parlamentar"][0]
    s = normalize_senator(raw)
    assert s["id"] == 10
    assert s["name"] == "Alan Rick"
    assert s["party"] == "UNIAO"
    assert s["state"] == "AC"


def test_fetch_senators_uses_accept_json() -> None:
    captured: dict = {}

    def fake_open(request, timeout=None):
        captured["accept"] = request.get_header("Accept")
        captured["url"] = request.full_url
        return FakeResponse(_senators_envelope())

    client = SenadoClient(url_open=fake_open, sleep=lambda _s: None)
    senators = client.fetch_senators()
    assert len(senators) == 2
    assert captured["accept"] == "application/json"
    assert captured["url"].endswith("/senador/lista/atual")


def test_parse_br_money() -> None:
    assert parse_br_money("399,44") == 399.44
    assert parse_br_money("1.234,56") == 1234.56
    assert parse_br_money("") == 0.0
    assert parse_br_money(None) == 0.0


def test_ceaps_parsing_and_matching(tmp_path: Path) -> None:
    csv_text = "\n".join(
        [
            '"ULTIMA ATUALIZACAO";"30/06/2026"',
            "ANO;MES;SENADOR;TIPO_DESPESA;CNPJ_CPF;FORNECEDOR;DOCUMENTO;DATA;DETALHAMENTO;VALOR_REEMBOLSADO;COD_DOCUMENTO",
            "2026;1;ALAN RICK;Passagens;11.222.333/0001-44;Cia Aerea;1;05/01/2026;voo;1.000,50;9",
            "2026;2;ZENAIDE MAIA;Combustivel;55.666.777/0001-88;Posto X;2;10/02/2026;gas;200,00;10",
            "2026;3;FULANO EX-SENADOR;Aluguel;99.000.111/0001-22;Imob;3;01/03/2026;sala;500,00;11",
        ]
    )
    csv_path = tmp_path / "despesa_ceaps_2026.csv"
    csv_path.write_text(csv_text, encoding="latin-1")

    rows = iter_ceaps_rows(csv_path)
    assert len(rows) == 3  # preâmbulo pulado

    senators = [
        {"id": 10, "name": "Alan Rick"},
        {"id": 20, "name": "Zenaide Maia"},
    ]
    expenses = build_ceaps_expenses(rows, senators)
    # FULANO sem match (ex-senador no histórico) é descartado.
    assert len(expenses) == 2
    by_id = {e["deputy_id"]: e for e in expenses}
    assert by_id[10]["net_value"] == 1000.50
    assert by_id[10]["supplier_tax_id"] == "11.222.333/0001-44"
    assert by_id[20]["month"] == 2
    # DATA do CEAPS é DD/MM/AAAA -> convertida para ISO (usada pelo recesso).
    assert by_id[10]["document_date"] == "2026-01-05"
    assert by_id[20]["document_date"] == "2026-02-10"


def test_ceaps_date_to_iso() -> None:
    assert ceaps_date_to_iso("05/01/2026") == "2026-01-05"
    assert ceaps_date_to_iso("") is None
    assert ceaps_date_to_iso(None) is None
    assert ceaps_date_to_iso("not-a-date") is None


def test_build_voting_records_counts_absences() -> None:
    senators = [{"id": 10, "name": "Alan Rick"}]
    votacoes = [
        {"SiglaDescricaoVoto": "Sim", "SessaoPlenaria": {"DataSessao": "2024-05-01"}},
        {"SiglaDescricaoVoto": "Não", "SessaoPlenaria": {"DataSessao": "2024-05-02"}},
        {
            "SiglaDescricaoVoto": "Presente – Não registrou voto",
            "SessaoPlenaria": {"DataSessao": "2024-05-03"},
        },
        {"SiglaDescricaoVoto": "Sim", "SessaoPlenaria": {"DataSessao": "2020-01-01"}},  # fora
    ]
    records = build_voting_records(senators, {10: votacoes}, start_year=2023)
    r = records[0]
    assert r["nominal_voting_count"] == 3  # 2020 excluído
    assert r["votes_cast"] == 2
    assert r["absences"] == 1
    assert r["party_divergence_rate"] is None  # incoerência neutra


def test_build_production_records_counts_authorship() -> None:
    senators = [{"id": 10, "name": "Alan Rick"}]
    autorias = [
        {"IndicadorAutorPrincipal": "Sim", "Materia": {"Sigla": "PL"}},
        {"IndicadorAutorPrincipal": "Não", "Materia": {"Sigla": "RQS"}},
    ]
    records = build_production_records(senators, {10: autorias})
    r = records[0]
    assert r["authored_count"] == 2
    assert r["principal_author_count"] == 1
    assert r["output_index"] == 2


def test_describe_senate_vote_prefers_description_then_known_code_then_raw() -> None:
    with_description = {"DescricaoVoto": "Missão da Casa", "SiglaDescricaoVoto": "MIS"}
    assert describe_senate_vote(with_description) == "Missão da Casa"
    assert describe_senate_vote({"SiglaDescricaoVoto": "MIS"}) == "Ausente (missão oficial)"
    assert describe_senate_vote({"SiglaDescricaoVoto": "Sim"}) == "Sim"
    assert describe_senate_vote({}) == "—"


def test_build_individual_vote_records_shapes_history_and_filters_by_year() -> None:
    senators = [{"id": 10, "name": "Alan Rick"}]
    votacoes = [
        {
            "SessaoPlenaria": {"DataSessao": "2025-04-29"},
            "Materia": {"DescricaoIdentificacao": "PLP 48/2023", "Ementa": "Altera a LC 101."},
            "DescricaoVotacao": "Votação nominal do PLP 48/2023.",
            "DescricaoResultado": "Aprovado",
            "SiglaDescricaoVoto": "Sim",
        },
        {
            "SessaoPlenaria": {"DataSessao": "2020-01-01"},  # fora do start_year
            "Materia": {},
            "DescricaoVotacao": "Fora do período.",
            "DescricaoResultado": "Aprovado",
            "SiglaDescricaoVoto": "Sim",
        },
    ]
    records = build_individual_vote_records(senators, {10: votacoes}, start_year=2023)
    votes = records[0]["votes"]
    assert len(votes) == 1  # o voto de 2020 foi filtrado
    assert votes[0]["date"] == "2025-04-29"
    assert votes[0]["matter"] == "PLP 48/2023"
    assert votes[0]["ementa"] == "Altera a LC 101."
    assert votes[0]["result"] == "Aprovado"
    assert votes[0]["vote"] == "Sim"
