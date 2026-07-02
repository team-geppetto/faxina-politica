"""Manifesto de integridade dos artefatos públicos (SHA-256).

Como o portal não tem banco de dados em runtime, os artefatos consolidados em
`data/*.json` são a única "fonte da verdade" servida ao público — e são gerados
**deterministicamente** pelo pipeline (`io.write_json`, sort_keys+indent fixos).
Este módulo grava um manifesto no formato padrão do `sha256sum`, servido junto
com os dados, para que qualquer pessoa possa conferir se o arquivo que baixou
bate com o que o pipeline oficial gerou (`sha256sum -c` / `shasum -a 256 -c`).

Isso não substitui controles de repositório (PR review, branch protection, CI)
— ver SECURITY.md — mas dá uma forma independente e sem dependências de
verificar a integridade de um artefato publicado.
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

# Artefatos consolidados que valem a pena assinar — os "produtos finais" servidos
# ao frontend. Os shards (electoral/, propositions/, votes*/) não entram: são
# muitos arquivos pequenos e sua integridade decorre da dos índices que os geram.
DEFAULT_FILES = (
    "database.json",
    "database_senado.json",
    "president.json",
)


def compute_checksums(
    base_dir: str | Path, filenames: tuple[str, ...] = DEFAULT_FILES
) -> dict[str, str]:
    """SHA-256 hexdigest de cada arquivo existente em `filenames`, relativo a `base_dir`.

    Arquivos ausentes são pulados graciosamente (ex.: um checkout que só rodou o
    pipeline federal não tem `database_senado.json` ainda).
    """
    base = Path(base_dir)
    digests: dict[str, str] = {}
    for name in filenames:
        path = base / name
        if not path.exists():
            continue
        digests[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return digests


def format_checksums(digests: dict[str, str]) -> str:
    """Formato padrão do `sha256sum`/`shasum -a 256`: "<hex>  <nome>\\n" por linha."""
    return "".join(f"{digest}  {name}\n" for name, digest in sorted(digests.items()))


def write_checksums_file(
    base_dir: str | Path,
    output: str | Path,
    filenames: tuple[str, ...] = DEFAULT_FILES,
) -> dict[str, str]:
    digests = compute_checksums(base_dir, filenames)
    Path(output).write_text(format_checksums(digests), encoding="utf-8")
    return digests


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Gera o manifesto SHA-256 dos artefatos públicos consolidados."
    )
    parser.add_argument("--data-dir", default="data", help="Diretório com os artefatos gerados.")
    parser.add_argument(
        "--output",
        default="data/CHECKSUMS.sha256",
        help="Onde gravar o manifesto (formato sha256sum).",
    )
    parser.add_argument(
        "--files",
        nargs="+",
        default=list(DEFAULT_FILES),
        help="Nomes de arquivo (relativos a --data-dir) a assinar.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    digests = write_checksums_file(args.data_dir, args.output, tuple(args.files))
    print(f"Wrote {len(digests)} checksum(s) to {args.output}")


if __name__ == "__main__":
    main()
