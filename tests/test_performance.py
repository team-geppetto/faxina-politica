from __future__ import annotations

from poligrafo_politico.performance import (
    build_performance_record,
    calculate_indexes,
    count_deliberative_events,
    count_substantive_propositions,
    count_titular_bodies,
)


class FakePerformanceClient:
    def fetch_deputy_events(self, deputy_id, start_date, end_date, page_size=100):
        return [
            {"descricaoTipo": "Sessão Deliberativa"},
            {"descricaoTipo": "Audiência Pública"},
        ]

    def fetch_deputy_speeches(self, deputy_id, start_date, end_date, page_size=100):
        return [{"tipoDiscurso": "PELA ORDEM"}]

    def fetch_deputy_bodies(self, deputy_id, start_date, end_date, page_size=100):
        return [{"titulo": "Titular"}, {"titulo": "Suplente"}]

    def fetch_deputy_authored_propositions(self, deputy_id, year, page_size=100):
        return [{"siglaTipo": "PL"}, {"siglaTipo": "REQ"}]


def test_count_helpers_classify_productivity_inputs() -> None:
    assert count_deliberative_events([{"descricaoTipo": "Sessão Deliberativa"}]) == 1
    assert count_substantive_propositions([{"siglaTipo": "PL"}, {"siglaTipo": "REQ"}]) == 1
    assert count_titular_bodies([{"titulo": "Titular"}, {"titulo": "Suplente"}]) == 1


def test_build_performance_record_includes_absence_and_vacation_status() -> None:
    record = build_performance_record(
        FakePerformanceClient(),
        {"id": 1, "name": "Ana", "party": "ABC", "state": "SP"},
        year=2026,
        start_date="2026-01-01",
        end_date="2026-06-16",
        page_size=100,
    )

    assert record["event_count"] == 2
    assert record["deliberative_event_count"] == 1
    assert record["speech_count"] == 1
    assert record["authored_proposition_count"] == 2
    assert record["substantive_proposition_count"] == 1
    assert record["titular_committee_count"] == 1
    assert record["attendance"]["absence_count"] is None
    assert record["vacation_or_recess"]["individual_vacation_count"] is None


def test_calculate_indexes_adds_relative_productivity_index() -> None:
    records = calculate_indexes(
        [
            {
                "event_count": 10,
                "speech_count": 5,
                "authored_proposition_count": 4,
                "committee_membership_count": 2,
            },
            {
                "event_count": 5,
                "speech_count": 1,
                "authored_proposition_count": 1,
                "committee_membership_count": 1,
            },
        ]
    )

    assert records[0]["productivity_index"] > records[1]["productivity_index"]
    assert records[0]["peer_averages"]["event_count"] == 7.5
