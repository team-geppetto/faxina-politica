from __future__ import annotations

import hashlib
from pathlib import Path

from poligrafo_politico.checksums import (
    compute_checksums,
    format_checksums,
    write_checksums_file,
)


def test_compute_checksums_hashes_existing_files_and_skips_missing(tmp_path: Path) -> None:
    (tmp_path / "database.json").write_bytes(b'{"a": 1}')
    # "database_senado.json" e "president.json" não existem neste tmp_path.

    digests = compute_checksums(tmp_path)

    assert set(digests) == {"database.json"}
    assert digests["database.json"] == hashlib.sha256(b'{"a": 1}').hexdigest()


def test_compute_checksums_changes_with_content(tmp_path: Path) -> None:
    path = tmp_path / "president.json"
    path.write_bytes(b"v1")
    first = compute_checksums(tmp_path, ("president.json",))["president.json"]
    path.write_bytes(b"v2")
    second = compute_checksums(tmp_path, ("president.json",))["president.json"]

    assert first != second


def test_format_checksums_matches_sha256sum_format() -> None:
    digests = {"b.json": "bb", "a.json": "aa"}
    text = format_checksums(digests)
    # Ordenado por nome; "<hex>  <nome>\n" — formato lido por `sha256sum -c`.
    assert text == "aa  a.json\nbb  b.json\n"


def test_write_checksums_file_writes_manifest(tmp_path: Path) -> None:
    (tmp_path / "database_senado.json").write_bytes(b"conteudo")
    output = tmp_path / "CHECKSUMS.sha256"

    digests = write_checksums_file(tmp_path, output, ("database_senado.json", "president.json"))

    assert digests == {"database_senado.json": hashlib.sha256(b"conteudo").hexdigest()}
    text = output.read_text(encoding="utf-8")
    assert text == format_checksums(digests)
    assert "president.json" not in text  # arquivo ausente não entra no manifesto
