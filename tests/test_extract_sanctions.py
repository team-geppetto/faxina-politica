from __future__ import annotations

from pathlib import Path

from poligrafo_politico.extract_sanctions import (
    build_payload_from_progress,
    extract_sanctions_incremental,
    load_progress,
)
from poligrafo_politico.portal_transparencia import PortalTransparenciaError


class FakeClient:
    """Cliente fake: registra chamadas e pode falhar N vezes por tax_id."""

    def __init__(self, results: dict[str, list[dict]], fail_times: dict[str, int] | None = None):
        self.results = results
        self.fail_times = dict(fail_times or {})
        self.calls: list[str] = []

    def fetch_sanctions_for_tax_id(self, tax_id: str) -> list[dict]:
        self.calls.append(tax_id)
        if self.fail_times.get(tax_id, 0) > 0:
            self.fail_times[tax_id] -= 1
            raise PortalTransparenciaError("falha simulada")
        return list(self.results.get(tax_id, []))


def test_incremental_writes_checkpoint_and_resume_skips_done(tmp_path: Path) -> None:
    progress = tmp_path / "progress.jsonl"
    ids = ["1", "2", "3"]
    client = FakeClient({"2": [{"source": "CEIS", "sanctioned_tax_id": "2"}]})

    summary = extract_sanctions_incremental(client, ids, progress)
    assert summary["processed"] == 3
    assert summary["done_total"] == 3
    assert summary["remaining"] == 0
    assert summary["stopped_reason"] == "completed"

    # 2ª execução: tudo no checkpoint → não consulta de novo.
    client2 = FakeClient({})
    summary2 = extract_sanctions_incremental(client2, ids, progress)
    assert summary2["processed"] == 0
    assert summary2["done_total"] == 3
    assert client2.calls == []


def test_time_budget_stops_and_resumes(tmp_path: Path) -> None:
    progress = tmp_path / "progress.jsonl"
    ids = ["1", "2", "3"]
    client = FakeClient({})
    # started=0; loop1 check=0 (<1, processa "1"); loop2 check=1 (>=1, para).
    ticks = iter([0, 0, 1, 2, 3])
    summary = extract_sanctions_incremental(
        client, ids, progress, max_seconds=1, monotonic=lambda: next(ticks)
    )
    assert summary["processed"] == 1
    assert summary["remaining"] == 2
    assert summary["stopped_reason"] == "time_budget"

    # Retoma sem orçamento → conclui os 2 pendentes.
    resume = extract_sanctions_incremental(client, ids, progress)
    assert resume["processed"] == 2
    assert resume["remaining"] == 0
    assert resume["stopped_reason"] == "completed"
    assert client.calls == ["1", "2", "3"]


def test_failure_is_not_checkpointed_and_retried_next_run(tmp_path: Path) -> None:
    progress = tmp_path / "progress.jsonl"
    ids = ["1", "2", "3"]
    client = FakeClient({"2": [{"source": "CNEP", "sanctioned_tax_id": "2"}]}, fail_times={"2": 1})

    first = extract_sanctions_incremental(client, ids, progress)
    assert first["failures"] == 1
    assert first["done_total"] == 2  # 1 e 3 ok; 2 falhou
    assert first["remaining"] == 1

    second = extract_sanctions_incremental(client, ids, progress)
    assert second["processed"] == 1  # só o 2, agora com sucesso
    assert second["remaining"] == 0
    payload = build_payload_from_progress(load_progress(progress), ids)
    assert payload["status"] == "ok"
    assert payload["sanction_count"] == 1


def test_build_payload_status_partial_then_ok(tmp_path: Path) -> None:
    ids = ["1", "2"]
    partial = build_payload_from_progress({"1": []}, ids)
    assert partial["status"] == "partial"
    assert partial["queried_supplier_count"] == 1
    assert partial["supplier_tax_id_count"] == 2

    complete = build_payload_from_progress({"1": [], "2": []}, ids)
    assert complete["status"] == "ok"
    assert complete["queried_supplier_count"] == 2


def test_load_progress_tolerates_truncated_last_line(tmp_path: Path) -> None:
    progress = tmp_path / "progress.jsonl"
    progress.write_text(
        '{"tax_id": "1", "sanctions": []}\n{"tax_id": "2", "sanctions": [], "trunc',
        encoding="utf-8",
    )
    loaded = load_progress(progress)
    assert set(loaded) == {"1"}  # linha truncada ignorada
