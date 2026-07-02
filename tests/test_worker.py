from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from poligrafo_politico.io import read_json
from poligrafo_politico.worker import load_tz, next_run, parse_at, run_pipeline_once


def test_parse_at_validates_range() -> None:
    assert parse_at("02:00") == (2, 0)
    assert parse_at("23:59") == (23, 59)
    for bad in ("24:00", "01:60", "x:y"):
        try:
            parse_at(bad)
        except ValueError:
            continue
        raise AssertionError(f"deveria rejeitar {bad!r}")


def test_next_run_today_when_before_target() -> None:
    now = datetime(2026, 6, 21, 1, 0, tzinfo=UTC)
    assert next_run(now, 2, 0) == datetime(2026, 6, 21, 2, 0, tzinfo=UTC)


def test_next_run_tomorrow_when_after_or_at_target() -> None:
    after = datetime(2026, 6, 21, 3, 0, tzinfo=UTC)
    assert next_run(after, 2, 0) == datetime(2026, 6, 22, 2, 0, tzinfo=UTC)
    # Exatamente no horário também rola para o dia seguinte (estritamente após `now`).
    exact = datetime(2026, 6, 21, 2, 0, tzinfo=UTC)
    assert next_run(exact, 2, 0) == datetime(2026, 6, 22, 2, 0, tzinfo=UTC)


def test_load_tz_falls_back_to_utc_minus_3() -> None:
    # Fuso inexistente cai no offset fixo UTC-3 (Brasil sem DST desde 2019).
    tz = load_tz("Mars/Olympus")
    assert datetime(2026, 1, 1, tzinfo=tz).utcoffset().total_seconds() == -3 * 3600


def test_run_pipeline_once_writes_log_and_last_run(tmp_path: Path) -> None:
    captured: dict[str, object] = {}

    def fake_runner(cmd, log_file) -> int:
        captured["cmd"] = list(cmd)
        log_file.write("saída simulada do pipeline\n")
        return 0

    fixed = datetime(2026, 6, 21, 2, 0, 0, tzinfo=UTC)
    code = run_pipeline_once(
        ["--use-existing"], tmp_path, tz=UTC, runner=fake_runner, now=fixed
    )

    assert code == 0
    assert captured["cmd"][-1] == "--use-existing"

    last_run = read_json(tmp_path / "last_run.json")
    assert last_run["status"] == "ok"
    assert last_run["return_code"] == 0
    assert last_run["log_file"] == "pipeline_20260621_020000.log"

    log_path = tmp_path / "cache" / "pipeline_20260621_020000.log"
    log_text = log_path.read_text(encoding="utf-8")
    assert "saída simulada do pipeline" in log_text
    assert "[worker] start" in log_text


def test_run_pipeline_once_reports_error_code(tmp_path: Path) -> None:
    def failing_runner(cmd, log_file) -> int:
        log_file.write("boom\n")
        return 2

    fixed = datetime(2026, 6, 21, 2, 0, 0, tzinfo=UTC)
    code = run_pipeline_once([], tmp_path, tz=UTC, runner=failing_runner, now=fixed)

    assert code == 2
    last_run = read_json(tmp_path / "last_run.json")
    assert last_run["status"] == "error"
    assert last_run["return_code"] == 2
