import type { ScoreBand } from "../types";

// Semantic score bands from the PRD velocímetro.
export const BAND_COLORS: Record<ScoreBand, string> = {
  high: "#22c55e", // 800–1000 · alta integridade
  medium: "#eab308", // 500–799 · alerta
  low: "#ef4444", // 0–499 · risco crítico
};

export const BAND_LABELS: Record<ScoreBand, string> = {
  high: "Alta integridade",
  medium: "Alerta",
  low: "Risco crítico",
};

export function scoreBand(score: number): ScoreBand {
  if (score >= 800) return "high";
  if (score >= 500) return "medium";
  return "low";
}

export function scoreColor(score: number): string {
  return BAND_COLORS[scoreBand(score)];
}

// Stable, readable categorical palette for clustering by party.
const PALETTE = [
  "#60a5fa", "#f472b6", "#34d399", "#fbbf24", "#a78bfa", "#fb7185",
  "#22d3ee", "#facc15", "#4ade80", "#c084fc", "#f87171", "#38bdf8",
  "#fdba74", "#2dd4bf", "#e879f9", "#93c5fd", "#86efac", "#fca5a5",
  "#67e8f9", "#d8b4fe", "#fcd34d", "#5eead4", "#f9a8d4", "#bef264",
];

const paletteCache = new Map<string, string>();

/** Deterministic categorical color for any key (party, state, …). */
export function paletteColor(key: string): string {
  if (!paletteCache.has(key)) {
    let hash = 0;
    for (let i = 0; i < key.length; i += 1) {
      hash = (hash * 31 + key.charCodeAt(i)) % 1000000007;
    }
    paletteCache.set(key, PALETTE[hash % PALETTE.length]);
  }
  return paletteCache.get(key)!;
}

/** Deterministic color per party (alias of {@link paletteColor}). */
export function partyColor(party: string): string {
  return paletteColor(party);
}
