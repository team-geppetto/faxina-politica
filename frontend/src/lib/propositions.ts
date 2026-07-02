import type { Proposition } from "../types";

// Cache em memória por deputado — o arquivo só é baixado uma vez por sessão.
const cache = new Map<number, Proposition[]>();

/** Carrega a lista completa de proposições de autoria do deputado (data/propositions/<id>.json). */
export async function loadPropositions(deputyId: number): Promise<Proposition[]> {
  const cached = cache.get(deputyId);
  if (cached) return cached;
  const response = await fetch(`data/propositions/${deputyId}.json`);
  if (!response.ok) {
    cache.set(deputyId, []);
    return [];
  }
  const data = (await response.json()) as { propositions?: Proposition[] };
  const propositions = data.propositions ?? [];
  cache.set(deputyId, propositions);
  return propositions;
}

// Rótulos e ordem dos desfechos para agrupar a lista no card.
export const OUTCOME_LABELS: Record<string, string> = {
  became_law: "🏛️ Viraram norma",
  pending: "⏳ Em tramitação",
  archived: "🗄️ Arquivadas",
  rejected: "❌ Rejeitadas",
  withdrawn: "↩️ Retiradas",
  vetoed: "🚫 Vetadas",
  unknown: "• Outras",
};

const OUTCOME_ORDER = ["became_law", "pending", "archived", "rejected", "withdrawn", "vetoed", "unknown"];

/** Agrupa as proposições por desfecho, na ordem de exibição. */
export function groupByOutcome(propositions: Proposition[]): [string, Proposition[]][] {
  const groups = new Map<string, Proposition[]>();
  for (const prop of propositions) {
    const key = OUTCOME_LABELS[prop.outcome] ? prop.outcome : "unknown";
    (groups.get(key) ?? groups.set(key, []).get(key)!).push(prop);
  }
  return OUTCOME_ORDER.filter((key) => groups.has(key)).map((key) => [key, groups.get(key)!]);
}
