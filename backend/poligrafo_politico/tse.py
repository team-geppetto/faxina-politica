from __future__ import annotations

import csv
import glob
import shutil
import time
import unicodedata
import zipfile
from collections.abc import Callable, Iterable
from io import BytesIO
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

JsonObject = dict[str, Any]
UrlOpen = Callable[..., Any]

# The TSE has no stable query API; the documented, durable source is the bulk
# "consulta_cand" CSV (TSE Dados Abertos). Files are ISO-8859-1, ";"-delimited,
# one per UF inside consulta_cand_<ano>.zip.
TSE_OPEN_DATA_URL = "https://dadosabertos.tse.jus.br/dataset/candidatos"
TSE_CDN_TEMPLATE = (
    "https://cdn.tse.jus.br/estatistica/sead/odsele/consulta_cand/consulta_cand_{year}.zip"
)
CSV_ENCODING = "latin-1"
CSV_DELIMITER = ";"
# Código do cargo "Deputado Federal" na base do TSE.
FEDERAL_DEPUTY_POSITION_CODE = 6

# Cargos eletivos titulares cobertos pela camada eleitoral (exclui vice/suplente).
# Código do cargo (CD_CARGO) → (slug estável p/ arquivo/URL, rótulo legível).
ELECTORAL_POSITIONS: dict[int, tuple[str, str]] = {
    1: ("presidente", "Presidente"),
    3: ("governador", "Governador"),
    5: ("senador", "Senador"),
    6: ("deputado-federal", "Deputado Federal"),
    7: ("deputado-estadual", "Deputado Estadual"),
    8: ("deputado-distrital", "Deputado Distrital"),
}
# Presidente é cargo nacional (sem UF); agrupamos sob esta sigla.
NATIONAL_UF = "BR"

# Columns we read from consulta_cand (names are stable across recent elections).
COL_CARGO = "CD_CARGO"
COL_POSITION = "DS_CARGO"
COL_NAME = "NM_CANDIDATO"
COL_BALLOT_NAME = "NM_URNA_CANDIDATO"
COL_STATE = "SG_UF"
COL_PARTY = "SG_PARTIDO"
COL_CPF = "NR_CPF_CANDIDATO"
COL_BIRTH = "DT_NASCIMENTO"
COL_SQ = "SQ_CANDIDATO"
# APTO/INAPTO da candidatura. The 2022 layout dropped the older
# DS_DETALHE_SITUACAO_CAND column, so we read the detail only when present.
COL_SITUACAO = "DS_SITUACAO_CANDIDATURA"
COL_DETALHE = "DS_DETALHE_SITUACAO_CAND"
# Resultado da totalização no turno (ELEITO / NÃO ELEITO / SUPLENTE / ...).
COL_RESULT = "DS_SIT_TOT_TURNO"


def normalize_name(value: Any) -> str:
    text = unicodedata.normalize("NFKD", str(value or ""))
    text = "".join(character for character in text if not unicodedata.combining(character))
    return " ".join(text.upper().split())


def normalize_birth_date(value: Any) -> str:
    """TSE uses DD/MM/YYYY; return YYYY-MM-DD to match the Câmara birth_date."""
    raw = str(value or "").strip()
    if "/" in raw:
        parts = raw.split("/")
        if len(parts) == 3 and len(parts[2]) == 4:
            day, month, year = parts
            return f"{year}-{month.zfill(2)}-{day.zfill(2)}"
    return raw


def _position_code(row: JsonObject) -> int | None:
    raw = str(row.get(COL_CARGO) or "").strip()
    return int(raw) if raw.isdigit() else None


def normalize_candidate(row: JsonObject) -> JsonObject:
    code = _position_code(row)
    slug = ELECTORAL_POSITIONS.get(code, ("", ""))[0] if code is not None else ""
    return {
        "sq_candidate": row.get(COL_SQ),
        "position_code": code,
        "position_name": (row.get(COL_POSITION) or "").strip().upper(),
        "position_slug": slug,
        "name": row.get(COL_NAME),
        "ballot_name": row.get(COL_BALLOT_NAME),
        "normalized_name": normalize_name(row.get(COL_NAME)),
        "state": (row.get(COL_STATE) or "").strip().upper(),
        "party": (row.get(COL_PARTY) or "").strip().upper(),
        "cpf": row.get(COL_CPF),
        "birth_date": normalize_birth_date(row.get(COL_BIRTH)),
        # Situação geral da candidatura (APTO / INAPTO).
        "candidacy_status": row.get(COL_SITUACAO),
        # Detalhe do julgamento quando disponível (DEFERIDO / INDEFERIDO / CASSADO ...).
        "judgment_status": row.get(COL_DETALHE) or "",
        # Resultado do pleito (ELEITO / NÃO ELEITO / SUPLENTE / ...).
        "election_result": row.get(COL_RESULT),
    }


def iter_csv_rows(path: Path) -> Iterable[JsonObject]:
    with path.open("r", encoding=CSV_ENCODING, newline="") as handle:
        reader = csv.DictReader(handle, delimiter=CSV_DELIMITER)
        yield from reader


def resolve_csv_paths(source: str) -> list[Path]:
    """Accept a single CSV, a directory of CSVs, or a glob of consulta_cand files."""
    path = Path(source)
    if path.is_dir():
        return sorted(path.glob("consulta_cand_*.csv")) or sorted(path.glob("*.csv"))
    if any(character in source for character in "*?["):
        return sorted(Path(match) for match in glob.glob(source))
    return [path]


def load_candidates(
    source: str,
    position_code: int = FEDERAL_DEPUTY_POSITION_CODE,
) -> list[JsonObject]:
    """Load and normalize candidates for a position from local TSE CSV file(s)."""
    target = str(position_code)
    candidates: list[JsonObject] = []
    seen_sq: set[str] = set()
    for csv_path in resolve_csv_paths(source):
        if not csv_path.exists():
            continue
        for row in iter_csv_rows(csv_path):
            if str(row.get(COL_CARGO) or "").strip() != target:
                continue
            candidate = normalize_candidate(row)
            # The BRASIL/consolidated file repeats per-UF rows; dedupe by SQ_CANDIDATO.
            sq = str(candidate.get("sq_candidate") or "")
            if sq and sq in seen_sq:
                continue
            seen_sq.add(sq)
            candidates.append(candidate)
    return candidates


def load_all_candidates(
    source: str,
    position_codes: Iterable[int] = tuple(ELECTORAL_POSITIONS),
) -> list[JsonObject]:
    """Load+normalize candidates for several positions in a single pass over the CSVs.

    Unlike `load_candidates` (one position), this keeps every titular elective position
    (skips vice/suplente by default) for the electoral layer. Dedupes by SQ_CANDIDATO.
    """
    wanted = {int(code) for code in position_codes}
    candidates: list[JsonObject] = []
    seen_sq: set[str] = set()
    for csv_path in resolve_csv_paths(source):
        if not csv_path.exists():
            continue
        for row in iter_csv_rows(csv_path):
            if _position_code(row) not in wanted:
                continue
            candidate = normalize_candidate(row)
            sq = str(candidate.get("sq_candidate") or "")
            if sq and sq in seen_sq:
                continue
            seen_sq.add(sq)
            candidates.append(candidate)
    return candidates


def _download_bytes(
    url: str,
    url_open: UrlOpen = urlopen,
    sleep: Callable[[float], None] = time.sleep,
    timeout: float = 120.0,
    max_retries: int = 3,
    backoff_seconds: float = 2.0,
) -> bytes:
    # The TSE CDN rejects non-browser-like clients (HTTP 403); send realistic headers.
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept": "application/zip,application/octet-stream,*/*",
        "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8",
        "Referer": TSE_OPEN_DATA_URL,
    }
    for attempt in range(max_retries + 1):
        try:
            with url_open(Request(url, headers=headers), timeout=timeout) as response:
                return response.read()
        except (TimeoutError, URLError, HTTPError) as error:
            if attempt >= max_retries:
                raise
            del error
            sleep(backoff_seconds * (2**attempt))
    raise RuntimeError(f"unreachable retry state for {url}")


def download_consulta_cand(
    year: int,
    dest_dir: str | Path,
    url_open: UrlOpen = urlopen,
    sleep: Callable[[float], None] = time.sleep,
    force: bool = False,
) -> Path:
    """Download and extract the TSE consulta_cand_<year> zip into dest_dir.

    Returns the destination directory (suitable for `load_candidates`). The TSE CDN
    blocks some environments (HTTP 403); callers should keep a local-file fallback.
    """
    dest = Path(dest_dir)
    dest.mkdir(parents=True, exist_ok=True)

    existing = sorted(dest.glob(f"consulta_cand_{year}_*.csv"))
    if existing and not force:
        return dest

    url = TSE_CDN_TEMPLATE.format(year=year)
    print(f"Baixando {url} ...")
    data = _download_bytes(url, url_open=url_open, sleep=sleep)

    extracted = 0
    with zipfile.ZipFile(BytesIO(data)) as archive:
        for member in archive.namelist():
            if not member.lower().endswith(".csv"):
                continue
            target = dest / Path(member).name
            with archive.open(member) as source, open(target, "wb") as out:
                shutil.copyfileobj(source, out)
            extracted += 1
    print(f"Extraídos {extracted} CSV(s) em {dest}")
    return dest
