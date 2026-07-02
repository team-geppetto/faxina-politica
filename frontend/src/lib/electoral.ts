import type { Candidate, ElectoralIndex } from "../types";

// Ano da eleição de referência (prototipado com 2022; 2026 só sai em ago/2026).
export const ELECTORAL_YEAR = 2022;

// Emoji por cargo, para deixar o seletor mais legível.
export const POSITION_ICON: Record<string, string> = {
  presidente: "🇧🇷",
  governador: "🏛️",
  senador: "⚖️",
  "deputado-federal": "🏟️",
  "deputado-estadual": "🏢",
  "deputado-distrital": "🏙️",
};

let indexCache: ElectoralIndex | null = null;
const shardCache = new Map<string, Candidate[]>();

/** Índice da camada eleitoral (cargos/UFs + contagens) — baixado uma vez por sessão. */
export async function loadElectoralIndex(): Promise<ElectoralIndex | null> {
  if (indexCache) return indexCache;
  const response = await fetch(`data/electoral/${ELECTORAL_YEAR}/index.json`, { cache: "no-cache" });
  if (!response.ok) return null;
  indexCache = (await response.json()) as ElectoralIndex;
  return indexCache;
}

/** Lista de candidatos de um cargo numa UF (shard carregado sob demanda + cache). */
export async function loadCandidates(positionSlug: string, uf: string): Promise<Candidate[]> {
  const key = `${positionSlug}/${uf}`;
  const cached = shardCache.get(key);
  if (cached) return cached;
  const response = await fetch(`data/electoral/${ELECTORAL_YEAR}/${key}.json`);
  if (!response.ok) {
    shardCache.set(key, []);
    return [];
  }
  const data = (await response.json()) as { candidates?: Candidate[] };
  const candidates = data.candidates ?? [];
  shardCache.set(key, candidates);
  return candidates;
}

/** APTO/INAPTO normalizado para exibição (badge). */
export function isApto(candidate: Candidate): boolean {
  return (candidate.candidacy_status ?? "").trim().toUpperCase() === "APTO";
}

/** Eleito? (DS_SIT_TOT_TURNO começa com ELEITO; ≠ "NÃO ELEITO"). */
export function isElected(candidate: Candidate): boolean {
  return (candidate.election_result ?? "").trim().toUpperCase().startsWith("ELEITO");
}
