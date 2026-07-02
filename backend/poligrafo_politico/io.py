from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

JsonObject = dict[str, Any]


def read_json(path: Path) -> JsonObject:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: JsonObject) -> None:
    """Grava JSON determinístico (UTF-8, indent=2, sort_keys, newline final) de forma **atômica**.

    Escreve num arquivo temporário no mesmo diretório e troca via ``os.replace`` (atômico no mesmo
    filesystem), com ``fsync`` antes da troca. Assim, leitores concorrentes — em especial o frontend
    servindo ``data/`` por volume ao vivo enquanto o worker (FEAT-26) reprocessa — nunca enxergam um
    arquivo pela metade. Os bytes finais são idênticos aos da gravação direta (diff-estável).
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n"

    fd, tmp_name = tempfile.mkstemp(
        dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as tmp_file:
            tmp_file.write(text)
            tmp_file.flush()
            os.fsync(tmp_file.fileno())
        os.replace(tmp_name, path)
    except BaseException:
        # Não deixa lixo de gravação parcial em caso de falha.
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise

