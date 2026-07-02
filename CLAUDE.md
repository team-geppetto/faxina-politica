# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

**Polígrafo Político** — a civic, non-partisan tool that builds an Integrity Score (0–1000) for Brazilian federal deputies from public data. It is a JAMstack/serverless design with **no runtime database**: scheduled ETL scripts produce static JSON artifacts in `data/`, and a static frontend reads `data/database.json`. Target operational cost is R$ 0,00 (free API tiers + static hosting). See `MASTER-PLAN.md` and `PRD.md` for product scope and the score rules.

Most prose docs (README, PRD, MASTER-PLAN, STATUS) are in Portuguese.

## Commands

Docker is the primary workflow (`README.md`), but everything also runs locally with Python 3.12+ and no third-party runtime dependencies (the API clients use only `urllib` from the stdlib).

```bash
# Docker
docker compose build
docker compose run --rm app pytest
docker compose run --rm app ruff check .

# Local (after: pip install -e ".[dev]")
pytest                                    # pythonpath=backend is set in pyproject.toml
pytest tests/test_camara.py               # single file
pytest tests/test_camara.py::test_fetch_deputies_follows_next_page   # single test
ruff check .
```

Run the full ETL pipeline (reuses already-generated intermediate files with `--use-existing`):

```bash
python scripts/run_pipeline.py --use-existing
```

Serve the frontend (reads `data/database.json` via relative path):

```bash
python3 -m http.server 8000   # then open http://localhost:8000/frontend/
```

Sanctions extraction requires a Portal da Transparência token; without it the step is gracefully skipped:

```bash
PORTAL_TRANSPARENCIA_API_KEY=... python scripts/extract_sanctions.py
```

## Architecture

ETL is a linear pipeline of independent stages, each writing one deterministic JSON file to `data/`. Stages downstream consume the JSON of upstream stages, so they can be run and re-run in isolation.

```
extract_deputies → deputies.json
enrich_deputies  → deputies_enriched.json   (per-deputy detail)
extract_expenses → expenses.json            (CEAP, one year)
   ├─ fiscal_baseline → fiscal_baseline.json (per-deputy expense vs. overall/state/party average)
   ├─ compensation    → compensation.json    (salary, gabinete, auxílio-moradia, etc.)
   ├─ performance     → performance.json      (productivity index from events/speeches/propositions)
   └─ recess_analysis → recess_analysis.json  (spend + activity during constitutional recess windows)
extract_sanctions → sanctions.json          (Portal da Transparência CEIS/CNEP/CEPIM; optional)
build_database   → database.json            (consolidates everything + score + rankings; frontend input)
```

`backend/poligrafo_politico/run_pipeline.py` orchestrates all stages in order and is the canonical reference for how the pieces fit together and what each `build_payload(...)` needs.

### Conventions that matter

- **Package lives under `backend/`**, not the repo root. `pyproject.toml` sets `pythonpath=["backend"]` for pytest and the Dockerfile sets `PYTHONPATH=/app/backend`. The `scripts/*.py` files are thin wrappers that insert `backend/` into `sys.path` and call the module's `main()`; the real logic is in `backend/poligrafo_politico/<module>.py`. To add a stage, write the module (with `main()` and a `build_payload(...)`), add a matching `scripts/` wrapper, register a `[project.scripts]` entry in `pyproject.toml`, and wire it into `run_pipeline.py`.
- **Each ETL module separates pure logic from I/O**: a `build_payload(...)` / builder function that takes data and returns a dict, plus a `main()` that reads inputs, calls the builder, and `write_json`s the result. Keep new logic testable without touching the filesystem or network.
- **All JSON output goes through `io.write_json`**, which writes UTF-8, `indent=2`, `sort_keys=True`, trailing newline — deterministic and diff-stable. Do not hand-roll `json.dump`.
- **HTTP clients** (`camara.py`, `portal_transparencia.py`) take an injectable `url_open` and `sleep` so tests pass fakes; they never depend on `requests`. `CamaraClient` does dynamic pagination by following `rel:"next"` links and retries `429/5xx` with exponential backoff honoring `Retry-After`. Portal client self-throttles via `min_interval_seconds`. Respect documented rate limits (see `MASTER-PLAN.md` §3) when changing this.
- **API-to-internal field mapping** happens in `normalize_*` functions (Portuguese API keys → English snake_case internal keys). Government responses use Portuguese field names; internal artifacts and schemas use English.
- **`schemas/*.schema.json`** are the contracts for each `data/*.json` artifact. Update the matching schema when you change an artifact's shape.

### Score engine

Lives in `build_database.py`. Every deputy starts at **1000**; deductions are capped per pillar. Currently only the **fiscal pillar** (max −300) is implemented: a base penalty from spending above average ratios, plus −100 per distinct sanctioned supplier. The jurídico/ineficiência/incoerência pillars from `MASTER-PLAN.md` are not yet built. `build_rankings` derives the leaderboards the frontend shows.

## Testing

`pytest` with `test_*.py` under `tests/`. Tests **must not hit live government APIs** — inject a fake `url_open` (see `FakeResponse` in `tests/test_camara.py`) or feed builder functions in-memory dicts. Cover pagination, retry/backoff, normalization, and score math.

## Security

Never commit real API tokens or credentials. `credential.txt` exists locally and is excluded from the Docker build context via `.dockerignore`; keep it out of commits and fixtures. Secrets are passed via environment variables (e.g. `PORTAL_TRANSPARENCIA_API_KEY`).
