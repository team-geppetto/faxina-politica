"""Worker de CI/CD local (FEAT-26).

Roda o ETL (`scripts/run_pipeline.py`) num **cron diário** (padrão 02:00 BRT), escrevendo em
`data/` — que o serviço `frontend` serve por volume ao vivo. É feito para o **ambiente
controlado** (Docker local); não publica nada para fora (o deploy público é a FEAT-27, adiada).

Sem dependências novas: agendador em Python puro. Cada execução é isolada num subprocesso (uma
falha não derruba o agendador), com **log por execução** em `data/cache/pipeline_<timestamp>.log`
e um resumo em `data/last_run.json`.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
from collections.abc import Callable, Sequence
from datetime import datetime, timedelta, timezone, tzinfo
from pathlib import Path
from typing import IO
from zoneinfo import ZoneInfo

from poligrafo_politico.io import write_json

DEFAULT_TZ = "America/Sao_Paulo"
DEFAULT_AT = "02:00"

# Runner: recebe o comando e o arquivo de log (stdout/stderr vão para ele) e devolve o código de
# saída. Injetável para teste sem subprocesso real.
PipelineRunner = Callable[[Sequence[str], IO[str]], int]


def load_tz(name: str = DEFAULT_TZ) -> tzinfo:
    """Carrega o fuso IANA; cai para UTC-3 fixo se a base tzdata não estiver disponível.

    Imagens `slim` podem não trazer a base de fusos. O Brasil não observa horário de verão desde
    2019, então `America/Sao_Paulo` é estável em UTC-3 — um fallback seguro e sem dependências.
    """
    try:
        return ZoneInfo(name)
    except Exception:  # noqa: BLE001 - ausência de tzdata não deve quebrar o worker
        return timezone(timedelta(hours=-3))


def parse_at(value: str) -> tuple[int, int]:
    """Converte 'HH:MM' em (hora, minuto), validando os intervalos."""
    hour_str, minute_str = value.split(":", 1)
    hour, minute = int(hour_str), int(minute_str)
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError(f"horário inválido: {value!r} (esperado HH:MM)")
    return hour, minute


def next_run(now: datetime, hour: int, minute: int) -> datetime:
    """Próxima ocorrência diária de ``hour:minute`` estritamente após ``now`` (mesmo fuso)."""
    candidate = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if candidate <= now:
        candidate += timedelta(days=1)
    return candidate


def _subprocess_runner(cmd: Sequence[str], log_file: IO[str]) -> int:
    completed = subprocess.run(  # noqa: S603 - comando fixo, sem shell
        list(cmd), stdout=log_file, stderr=subprocess.STDOUT, check=False
    )
    return completed.returncode


def run_pipeline_once(
    pipeline_args: Sequence[str],
    data_dir: str | Path = "data",
    *,
    tz: tzinfo | None = None,
    runner: PipelineRunner | None = None,
    now: datetime | None = None,
) -> int:
    """Executa o pipeline uma vez; escreve o log da execução e atualiza `last_run.json`.

    Devolve o código de saída do pipeline (0 = sucesso).
    """
    tz = tz or load_tz()
    runner = runner or _subprocess_runner
    data_path = Path(data_dir)
    log_dir = data_path / "cache"
    log_dir.mkdir(parents=True, exist_ok=True)

    started = now or datetime.now(tz)
    log_path = log_dir / f"pipeline_{started.strftime('%Y%m%d_%H%M%S')}.log"
    cmd = [sys.executable, "scripts/run_pipeline.py", *pipeline_args]

    with log_path.open("w", encoding="utf-8") as log_file:
        log_file.write(f"[worker] start {started.isoformat()}\n[worker] cmd: {' '.join(cmd)}\n")
        log_file.flush()
        return_code = runner(cmd, log_file)

    finished = datetime.now(tz)
    write_json(
        data_path / "last_run.json",
        {
            "status": "ok" if return_code == 0 else "error",
            "return_code": return_code,
            "started_at": started.isoformat(),
            "finished_at": finished.isoformat(),
            "duration_seconds": round((finished - started).total_seconds(), 1),
            "command": cmd,
            "log_file": log_path.name,
        },
    )
    print(
        f"[worker] run {'ok' if return_code == 0 else 'ERRO'} "
        f"(code={return_code}) → {data_path / 'last_run.json'} · log {log_path.name}",
        flush=True,
    )
    return return_code


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Worker local: roda o ETL num cron diário, atualizando data/ (FEAT-26)."
    )
    parser.add_argument("--at", default=DEFAULT_AT, help="Horário diário HH:MM (padrão 02:00).")
    parser.add_argument("--tz", default=DEFAULT_TZ, help="Fuso IANA (padrão America/Sao_Paulo).")
    parser.add_argument("--data-dir", default="data", help="Diretório de saída do ETL.")
    parser.add_argument(
        "--once",
        action="store_true",
        help="Roda o pipeline uma vez agora e sai (não agenda).",
    )
    parser.add_argument(
        "pipeline_args",
        nargs=argparse.REMAINDER,
        help="Args repassados ao run_pipeline.py (após '--'), ex.: -- --use-existing.",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    args = parse_args(argv)
    hour, minute = parse_at(args.at)
    tz = load_tz(args.tz)
    # REMAINDER pode capturar o separador '--'; descarta-o.
    pipeline_args = [arg for arg in args.pipeline_args if arg != "--"]

    if args.once:
        sys.exit(run_pipeline_once(pipeline_args, args.data_dir, tz=tz))

    print(
        f"[worker] agendado para {args.at} ({args.tz}), diário. "
        f"Pipeline: run_pipeline.py {' '.join(pipeline_args)}".rstrip(),
        flush=True,
    )
    while True:
        now = datetime.now(tz)
        target = next_run(now, hour, minute)
        sleep_seconds = max(0.0, (target - now).total_seconds())
        print(
            f"[worker] próximo run: {target.isoformat()} (em {int(sleep_seconds)}s)",
            flush=True,
        )
        time.sleep(sleep_seconds)
        run_pipeline_once(pipeline_args, args.data_dir, tz=tz)


if __name__ == "__main__":
    main()
