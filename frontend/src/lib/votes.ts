import type { VoteRecord } from "../types";
import type { OfficeMeta } from "./data";

// Cache em memória por (cargo, id) — o arquivo só é baixado uma vez por sessão.
const cache = new Map<string, VoteRecord[]>();

/** Carrega o histórico de votação nominal do parlamentar (data/votes[_senado]/<id>.json). */
export async function loadVotes(deputyId: number, office: OfficeMeta): Promise<VoteRecord[]> {
  const key = `${office.votesDir}/${deputyId}`;
  const cached = cache.get(key);
  if (cached) return cached;
  const response = await fetch(`${office.votesDir}/${deputyId}.json`);
  if (!response.ok) {
    cache.set(key, []);
    return [];
  }
  const data = (await response.json()) as { votes?: VoteRecord[] };
  const votes = data.votes ?? [];
  cache.set(key, votes);
  return votes;
}

// Classe CSS por tipo de voto (cor do badge).
export function voteClass(vote: string): string {
  const v = vote.trim().toLowerCase();
  if (v === "sim") return "vote-sim";
  if (v === "não" || v === "nao") return "vote-nao";
  if (v === "ausente" || v.startsWith("ausente") || v.startsWith("não registrou")) {
    return "vote-ausente";
  }
  if (v.startsWith("abst")) return "vote-abstencao";
  return "vote-outro";
}

// Rótulos legíveis para o sinal de recesso (Câmara tem atividade; Senado só gasto).
export const RECESS_SIGNAL_LABELS: Record<string, string> = {
  no_recess_spending: "Sem gasto no recesso",
  spending_without_recorded_activity: "Gastou, sem atividade registrada",
  high_spending_per_recorded_activity: "Gasto alto por atividade registrada",
  spending_with_recorded_activity: "Gastou, com atividade registrada",
  spending_activity_unavailable: "Gastou (sem dado de atividade para este cargo)",
};
