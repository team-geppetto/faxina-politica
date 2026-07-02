#!/usr/bin/env bash
# Varredura completa de sanções (CEIS/CNEP/CEPIM), resumível, em ciclos com orçamento de tempo.
# Roda dentro do container `sanctions` (docker compose). Cada ciclo avança a partir do checkpoint
# (data/cache/sanctions/progress.jsonl) e reescreve data/sanctions.json; encerra ao concluir.
#
# Variáveis: SANCTIONS_BUDGET_SECONDS (padrão 1800) e PORTAL_TRANSPARENCIA_API_KEY (obrigatória).

BUDGET="${SANCTIONS_BUDGET_SECONDS:-1800}"

if [ -z "${PORTAL_TRANSPARENCIA_API_KEY:-}" ]; then
  echo "[sweep] PORTAL_TRANSPARENCIA_API_KEY não definida — abortando." >&2
  exit 1
fi

echo "[sweep] início $(date -u +%FT%TZ) · orçamento ${BUDGET}s/ciclo"
while true; do
  python scripts/extract_sanctions.py \
    --expenses data/expenses.json \
    --progress data/cache/sanctions/progress.jsonl \
    --output data/sanctions.json \
    --max-seconds "${BUDGET}"

  status="$(python -c 'import json;print(json.load(open("data/sanctions.json")).get("status",""))' 2>/dev/null)"
  if [ "${status}" = "ok" ]; then
    echo "[sweep] concluído $(date -u +%FT%TZ) — sanctions.json status=ok"
    break
  fi
  sleep 10
done
