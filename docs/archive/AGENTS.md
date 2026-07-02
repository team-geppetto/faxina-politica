# Repository Guidelines

## Project Structure & Module Organization

This repository currently contains planning and integration artifacts for the Polígrafo Político MVP:

- `PRD.md`, `MASTER-PLAN.md`, and `TEAM-STRUCTURE.md` describe product scope, architecture, and team responsibilities.
- `portal_transparencia_api_doc.json` stores API reference material for Portal da Transparência integration.
- `REGRAS-DE-USO-PORTAL-TRANSPARENCIA.txt` documents external API usage constraints.
- `credential.txt` exists locally and must be treated as sensitive.

As implementation begins, keep backend ETL scripts under `scripts/` or `backend/`, generated static data under `data/`, frontend code under `src/` or `app/`, and automated tests under `tests/`.

## Build, Test, and Development Commands

No build system is configured yet. Add commands in the relevant tool manifest when implementation starts, for example:

- `python -m pytest` runs Python ETL tests.
- `python scripts/extract_camara.py` runs a local data extraction job.
- `npm run dev` starts the static frontend during development.
- `npm run build` creates the production static site.

Prefer reproducible commands that work from the repository root.

## Coding Style & Naming Conventions

Use clear, descriptive names tied to the project domain, such as `extract_deputies.py`, `calculate_score.py`, or `candidate-profile.tsx`. Python code should use 4-space indentation, `snake_case` for functions and files, and type hints where practical. Frontend code should use `camelCase` for variables and `PascalCase` for components.

Keep generated data deterministic and formatted consistently. JSON files should be UTF-8, pretty-printed, and stable enough for meaningful diffs.

## Testing Guidelines

Add tests alongside implementation. For Python, prefer `pytest` with files named `test_*.py`. Cover score calculation rules, pagination, throttling, retry/backoff behavior, and parsing of government API responses. For frontend work, add component or integration tests once a framework is selected.

Tests must not call live government APIs by default; use fixtures or mocked HTTP responses.

## Commit & Pull Request Guidelines

No Git history is available from the current checkout, so use Conventional Commits until a project-specific convention is established, for example `feat: add camara extractor` or `docs: update api usage rules`.

Pull requests should include a concise summary, validation steps, linked issues when applicable, and screenshots for UI changes. For data pipeline changes, include sample output or fixture diffs.

## Security & Configuration Tips

Do not commit real API tokens, personal credentials, or downloaded sensitive datasets. Move secrets to environment variables or CI secrets before automation is added. Respect documented API limits, including throttling, pagination, and exponential backoff.
