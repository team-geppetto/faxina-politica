from __future__ import annotations

from poligrafo_politico.camara import (
    normalize_orientation,
    normalize_vote,
    normalize_voting,
)
from poligrafo_politico.voting_analysis import (
    aggregate_deputy_voting,
    build_individual_vote_records,
    build_orientation_lookup,
    collect_voting_details,
    date_windows,
    fetch_votings_in_windows,
    is_plenary,
    select_nominal_votings,
    votes_disagree,
    write_deputy_vote_files,
)


def test_build_orientation_lookup_expands_federations_and_blocs() -> None:
    known = {"PT", "PCDOB", "PV", "PL"}
    orientations = [
        {"party_bloc": "Federação Brasil da Esperança (PT/PCdoB/PV)", "orientation": "Sim"},
        {"party_bloc": "PL", "orientation": "Não"},
        {"party_bloc": "Governo", "orientation": "Sim"},  # no party token -> ignored
    ]
    lookup = build_orientation_lookup(orientations, known)
    assert lookup["PT"] == "Sim"
    assert lookup["PCDOB"] == "Sim"
    assert lookup["PV"] == "Sim"
    assert lookup["PL"] == "Não"
    assert "GOVERNO" not in known  # the bloc label isn't treated as a party


def test_collect_voting_details_uses_cache(tmp_path) -> None:
    class CountingClient:
        def __init__(self) -> None:
            self.calls = 0

        def fetch_voting_votes(self, voting_id):
            self.calls += 1
            return [{"deputy_id": 1, "party": "PT", "vote_type": "Sim"}]

        def fetch_voting_orientations(self, voting_id):
            return [{"party_bloc": "PT", "orientation": "Sim"}]

    client = CountingClient()
    votings = [{"id": "2442848-50"}]
    collect_voting_details(client, votings, workers=1, cache_dir=str(tmp_path))
    second = collect_voting_details(client, votings, workers=1, cache_dir=str(tmp_path))
    assert client.calls == 1  # second run is served from the cache
    assert second[0]["votes"][0]["party"] == "PT"


def test_is_plenary_matches_only_plenary_body() -> None:
    assert is_plenary({"body": "PLEN"}) is True
    assert is_plenary({"body": " plen "}) is True
    assert is_plenary({"body": "CCJC"}) is False
    assert is_plenary({"body": None}) is False


def test_date_windows_splits_long_ranges_and_covers_edges() -> None:
    windows = date_windows("2026-01-01", "2026-06-17", window_days=28)
    # First window starts at the start; windows are contiguous and bounded.
    assert windows[0][0] == "2026-01-01"
    assert windows[0][1] == "2026-01-28"
    assert windows[-1][1] == "2026-06-17"
    assert all(len(start) == 10 and len(end) == 10 for start, end in windows)


def test_fetch_votings_in_windows_merges_and_dedupes() -> None:
    class FakeClient:
        def __init__(self) -> None:
            self.calls: list[tuple[str, str]] = []

        def fetch_votings(self, start_date, end_date):
            self.calls.append((start_date, end_date))
            # Same voting id appears in two windows; must be deduped.
            return [{"id": "A"}, {"id": "B"}] if start_date == "2026-01-01" else [{"id": "B"}]

    client = FakeClient()
    votings = fetch_votings_in_windows(client, "2026-01-01", "2026-03-01")
    assert {v["id"] for v in votings} == {"A", "B"}
    assert len(votings) == 2
    assert len(client.calls) >= 2


def test_normalizers_map_portuguese_keys() -> None:
    voting = normalize_voting(
        {"id": "1", "dataHoraRegistro": "2026-03-01T10:00", "siglaOrgao": "PLEN", "aprovacao": 1}
    )
    assert voting["id"] == "1"
    assert voting["body"] == "PLEN"
    assert voting["approved"] == 1

    vote = normalize_vote(
        {"tipoVoto": "Sim", "deputado_": {"id": 7, "nome": "Ana", "siglaPartido": "ABC"}}
    )
    assert vote["deputy_id"] == 7
    assert vote["party"] == "ABC"
    assert vote["vote_type"] == "Sim"

    orientation = normalize_orientation({"siglaPartidoBloco": "ABC", "orientacaoVoto": "Não"})
    assert orientation == {"party_bloc": "ABC", "orientation": "Não", "leadership_type": None}


def test_votes_disagree_only_for_binding_orientations() -> None:
    assert votes_disagree("Sim", "Não") is True
    assert votes_disagree("Não", "Não") is False
    assert votes_disagree("Sim", "Liberado") is False
    assert votes_disagree("Sim", None) is False


def test_select_nominal_votings_drops_votings_without_votes() -> None:
    details = [
        {"voting": {"id": "1"}, "votes": [{"deputy_id": 1, "vote_type": "Sim"}]},
        {"voting": {"id": "2"}, "votes": []},
    ]
    assert [detail["voting"]["id"] for detail in select_nominal_votings(details)] == ["1"]


def _detail(voting_id, votes, orientations=None):
    return {"voting": {"id": voting_id}, "votes": votes, "orientations": orientations or []}


def test_aggregate_counts_absences_and_party_divergences() -> None:
    deputies = [
        {"id": 1, "name": "Ana", "party": "ABC", "state": "SP"},
        {"id": 2, "name": "Bruno", "party": "ABC", "state": "RJ"},
    ]
    details = [
        _detail(
            "1",
            votes=[
                {"deputy_id": 1, "party": "ABC", "vote_type": "Sim"},
                {"deputy_id": 2, "party": "ABC", "vote_type": "Não"},
            ],
            orientations=[{"party_bloc": "ABC", "orientation": "Sim"}],
        ),
        _detail(
            "2",
            votes=[{"deputy_id": 1, "party": "ABC", "vote_type": "Sim"}],
            orientations=[{"party_bloc": "ABC", "orientation": "Liberado"}],
        ),
    ]

    records = {record["deputy_id"]: record for record in aggregate_deputy_voting(deputies, details)}

    # Ana voted in both nominal votings -> no absence; followed the one binding orientation.
    assert records[1]["votes_cast"] == 2
    assert records[1]["absences"] == 0
    assert records[1]["votes_with_party_orientation"] == 1
    assert records[1]["party_divergences"] == 0
    assert records[1]["party_divergence_rate"] == 0.0

    # Bruno missed voting "2" -> one absence; diverged from the binding orientation in "1".
    assert records[2]["votes_cast"] == 1
    assert records[2]["absences"] == 1
    assert records[2]["absence_rate"] == 0.5
    assert records[2]["party_divergences"] == 1
    assert records[2]["party_divergence_rate"] == 1.0


def _rich_detail(voting_id, date, description, approved, votes) -> dict:
    return {
        "voting": {
            "id": voting_id,
            "date": date,
            "description": description,
            "approved": approved,
            "proposition_description": None,
        },
        "votes": votes,
        "orientations": [],
    }


def test_build_individual_vote_records_marks_absence_and_sorts_by_date_desc() -> None:
    deputies = [{"id": 1, "name": "Ana"}, {"id": 2, "name": "Bruno"}]
    details = [
        _rich_detail(
            "1",
            "2026-01-10",
            "Aprovado o PL 1/2026.",
            1,
            votes=[{"deputy_id": 1, "vote_type": "Sim"}],  # Bruno didn't vote -> Ausente
        ),
        _rich_detail(
            "2",
            "2026-02-20",
            "Rejeitado o PL 2/2026.",
            0,
            votes=[{"deputy_id": 1, "vote_type": "Não"}, {"deputy_id": 2, "vote_type": "Sim"}],
        ),
    ]
    records = {r["deputy_id"]: r["votes"] for r in build_individual_vote_records(deputies, details)}

    # Sorted by date desc: the Feb voting comes first.
    assert [v["date"] for v in records[1]] == ["2026-02-20", "2026-01-10"]
    assert records[1][0]["vote"] == "Não"
    assert records[1][0]["result"] == "Rejeitada"
    assert records[1][1]["result"] == "Aprovada"

    # Bruno was absent in the Jan voting.
    by_date = {v["date"]: v for v in records[2]}
    assert by_date["2026-01-10"]["vote"] == "Ausente"
    assert by_date["2026-02-20"]["vote"] == "Sim"


def test_write_deputy_vote_files_writes_one_file_per_deputy(tmp_path) -> None:
    records = [
        {"deputy_id": 1, "votes": [{"date": "2026-01-01", "vote": "Sim"}]},
        {"deputy_id": 2, "votes": []},
    ]
    written = write_deputy_vote_files(records, tmp_path)
    assert written == 2

    import json

    data = json.loads((tmp_path / "1.json").read_text(encoding="utf-8"))
    assert data == {
        "deputy_id": 1,
        "count": 1,
        "votes": [{"date": "2026-01-01", "vote": "Sim"}],
    }
    empty = json.loads((tmp_path / "2.json").read_text(encoding="utf-8"))
    assert empty["count"] == 0
