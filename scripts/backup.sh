#!/usr/bin/env bash
#
# Backup / restore do projeto Polígrafo Político.
#
# Uso:
#   scripts/backup.sh backup  [--output-dir DIR] [--include-credentials]
#   scripts/backup.sh restore <arquivo.tar.gz> [--dest DIR] [--force]
#   scripts/backup.sh help
#
# - O backup gera um .tar.gz versionado por data, FORA do diretório do projeto
#   (evita recursão), excluindo o que é regenerável (.venv, caches, dist,
#   node_modules, __pycache__) e, por segurança, o credential.txt.
# - O restore extrai o arquivo criando <dest>/<nome-do-projeto>; recusa
#   sobrescrever um diretório existente a menos que --force seja passado.
#
# Não agenda nem cria rotinas: é só a ferramenta.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
PROJECT_NAME="$(basename "${PROJECT_ROOT}")"
PROJECT_PARENT="$(dirname "${PROJECT_ROOT}")"

# Padrões excluídos do backup (relativos à raiz do arquivo, com prefixo do projeto
# quando necessário). __pycache__/*.pyc/.DS_Store são genéricos (qualquer nível).
EXCLUDES=(
  "${PROJECT_NAME}/.venv"
  "${PROJECT_NAME}/.pytest_cache"
  "${PROJECT_NAME}/.ruff_cache"
  "${PROJECT_NAME}/.git"
  "${PROJECT_NAME}/frontend/dist"
  "${PROJECT_NAME}/frontend/node_modules"
  "__pycache__"
  "*.pyc"
  ".DS_Store"
  ".env"
  ".env.*"
)

err()  { printf '\033[31m%s\033[0m\n' "$*" >&2; }
info() { printf '\033[36m%s\033[0m\n' "$*"; }
ok()   { printf '\033[32m%s\033[0m\n' "$*"; }

usage() {
  sed -n '3,16p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
}

human_size() {
  # Tamanho legível de um arquivo, portável (macOS/Linux).
  if du -h "$1" >/dev/null 2>&1; then du -h "$1" | cut -f1; else echo "?"; fi
}

cmd_backup() {
  local output_dir="${PROJECT_PARENT}/${PROJECT_NAME}-backups"
  local include_credentials=0

  while [[ $# -gt 0 ]]; do
    case "$1" in
      --output-dir) output_dir="${2:?--output-dir requer um caminho}"; shift 2 ;;
      --include-credentials) include_credentials=1; shift ;;
      *) err "Opção desconhecida para backup: $1"; exit 2 ;;
    esac
  done

  local excludes=("${EXCLUDES[@]}")
  if [[ "${include_credentials}" -eq 0 ]]; then
    excludes+=("${PROJECT_NAME}/credential.txt")
  else
    info "Aviso: incluindo credential.txt (segredo) no backup."
  fi

  mkdir -p "${output_dir}"
  local ts archive
  ts="$(date +%Y%m%d-%H%M%S)"
  archive="${output_dir}/${PROJECT_NAME}-backup-${ts}.tar.gz"

  local exclude_args=()
  local pattern
  for pattern in "${excludes[@]}"; do
    exclude_args+=(--exclude="${pattern}")
  done

  info "Gerando backup de '${PROJECT_NAME}'..."
  tar -czf "${archive}" -C "${PROJECT_PARENT}" "${exclude_args[@]}" "${PROJECT_NAME}"

  info "Verificando integridade..."
  gzip -t "${archive}"

  local entries
  entries="$(tar -tzf "${archive}" | wc -l | tr -d ' ')"
  ok "Backup criado: ${archive}"
  ok "Tamanho: $(human_size "${archive}") · Entradas: ${entries}"
}

cmd_restore() {
  local archive="" dest="." force=0
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --dest)  dest="${2:?--dest requer um caminho}"; shift 2 ;;
      --force) force=1; shift ;;
      -*)      err "Opção desconhecida para restore: $1"; exit 2 ;;
      *)       archive="$1"; shift ;;
    esac
  done

  [[ -n "${archive}" ]] || { err "Informe o arquivo .tar.gz para restaurar."; usage; exit 2; }
  [[ -f "${archive}" ]] || { err "Arquivo não encontrado: ${archive}"; exit 1; }

  info "Verificando integridade do arquivo..."
  gzip -t "${archive}"

  # Descobre o diretório-raiz dentro do arquivo (ex.: pinochio/).
  local top
  top="$(tar -tzf "${archive}" | head -1 | cut -d/ -f1)"
  mkdir -p "${dest}"
  local target="${dest%/}/${top}"

  if [[ -e "${target}" && "${force}" -ne 1 ]]; then
    err "Destino já existe: ${target}"
    err "Use --force para sobrescrever ou --dest para outro local."
    exit 1
  fi

  info "Restaurando '${top}' em '${dest}'..."
  tar -xzf "${archive}" -C "${dest}"
  ok "Restaurado em: ${target}"
  info "Lembre-se: credential.txt e .venv/node_modules não vêm no backup; recrie-os."
}

main() {
  local sub="${1:-help}"
  shift || true
  case "${sub}" in
    backup)  cmd_backup "$@" ;;
    restore) cmd_restore "$@" ;;
    help|-h|--help) usage ;;
    *) err "Subcomando desconhecido: ${sub}"; usage; exit 2 ;;
  esac
}

main "$@"
