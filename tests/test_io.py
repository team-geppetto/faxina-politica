from __future__ import annotations

from pathlib import Path

from poligrafo_politico.io import read_json, write_json


def test_write_json_roundtrip_is_deterministic(tmp_path: Path) -> None:
    path = tmp_path / "out.json"
    write_json(path, {"b": 1, "a": 2})
    text = path.read_text(encoding="utf-8")
    # UTF-8, indent=2, sort_keys, newline final (diff-estável).
    assert text == '{\n  "a": 2,\n  "b": 1\n}\n'
    assert read_json(path) == {"a": 2, "b": 1}


def test_write_json_overwrites_and_leaves_no_temp_files(tmp_path: Path) -> None:
    path = tmp_path / "data.json"
    write_json(path, {"v": 1})
    write_json(path, {"v": 2})
    assert read_json(path) == {"v": 2}
    # A gravação atômica não pode deixar lixo (.data.json.*.tmp) no diretório.
    leftovers = [p.name for p in tmp_path.iterdir() if p.name != "data.json"]
    assert leftovers == []


def test_write_json_is_atomic_no_partial_on_failure(tmp_path: Path) -> None:
    path = tmp_path / "keep.json"
    write_json(path, {"ok": True})

    class Unserializable:
        pass

    # Uma falha de serialização não pode corromper o arquivo já existente nem deixar .tmp.
    try:
        write_json(path, {"bad": Unserializable()})
    except TypeError:
        pass
    assert read_json(path) == {"ok": True}
    leftovers = [p.name for p in tmp_path.iterdir() if p.name != "keep.json"]
    assert leftovers == []
