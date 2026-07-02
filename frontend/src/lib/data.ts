import type { Database, Deputy, ScoreBand } from "../types";
import { scoreBand } from "./colors";
import { type Spectrum, spectrumOf } from "./spectrum";

// Cargos cobertos com perfil completo (FEAT-04/FEAT-36). Cada um tem sua própria base
// (normalização por percentil dentro do cargo) e rótulos próprios.
export type Office = "camara" | "senado";

export interface OfficeMeta {
  file: string;
  insights: string; // arquivo de destaques (landing)
  votesDir: string; // diretório do histórico de votação nominal por parlamentar
  label: string; // título da casa
  icon: string;
  singular: string; // "Deputado" / "Senador"
  plural: string; // "Deputados" / "Senadores"
  quota: string; // "CEAP" / "CEAPS"
  // Períodos apurados (rótulos honestos por cargo).
  votingPeriod: string;
  productionPeriod: string;
  recessHasActivityData: boolean; // se há correlação de atividade no recesso (só Câmara)
}

export const OFFICES: Record<Office, OfficeMeta> = {
  camara: {
    file: "data/database.json",
    insights: "data/insights.json",
    votesDir: "data/votes",
    label: "Câmara dos Deputados",
    icon: "🏛️",
    singular: "Deputado",
    plural: "Deputados",
    quota: "CEAP",
    votingPeriod: "votações nominais de 2026",
    productionPeriod: "legislatura 2023–2026 (proposições com desfecho)",
    recessHasActivityData: true,
  },
  senado: {
    file: "data/database_senado.json",
    insights: "data/insights_senado.json",
    votesDir: "data/votes_senado",
    label: "Senado Federal",
    icon: "⚖️",
    singular: "Senador",
    plural: "Senadores",
    quota: "CEAPS",
    votingPeriod: "votações nominais da legislatura (2023+)",
    productionPeriod: "matérias de autoria acumuladas no mandato",
    recessHasActivityData: false,
  },
};

export async function loadDatabase(office: Office = "camara"): Promise<Database> {
  const meta = OFFICES[office];
  const response = await fetch(meta.file, { cache: "no-cache" });
  if (!response.ok) {
    throw new Error(
      `Não foi possível carregar ${meta.file} (HTTP ${response.status}). ` +
        "Gere a base com o pipeline ETL.",
    );
  }
  return (await response.json()) as Database;
}

export interface Filters {
  query: string;
  party: string;
  state: string;
  band: ScoreBand | "all";
  spectrum: Spectrum | "all";
  sort: SortKey;
}

export type SortKey =
  | "integrity_desc"
  | "integrity_asc"
  | "expenses_desc"
  | "productivity_desc"
  | "absence_desc"
  | "penalty_desc";

export const DEFAULT_FILTERS: Filters = {
  query: "",
  party: "all",
  state: "all",
  band: "all",
  spectrum: "all",
  sort: "integrity_desc",
};

const SORTERS: Record<SortKey, (a: Deputy, b: Deputy) => number> = {
  integrity_desc: (a, b) => b.score.integrity - a.score.integrity,
  integrity_asc: (a, b) => a.score.integrity - b.score.integrity,
  expenses_desc: (a, b) => (b.fiscal.total_net_expenses ?? 0) - (a.fiscal.total_net_expenses ?? 0),
  productivity_desc: (a, b) =>
    (b.performance.productivity_index ?? 0) - (a.performance.productivity_index ?? 0),
  absence_desc: (a, b) => (b.voting.absence_rate ?? -1) - (a.voting.absence_rate ?? -1),
  penalty_desc: (a, b) => b.score.total_penalty - a.score.total_penalty,
};

export function applyFilters(deputies: Deputy[], filters: Filters): Deputy[] {
  const query = filters.query.trim().toLowerCase();
  const result = deputies.filter((deputy) => {
    if (filters.party !== "all" && deputy.party !== filters.party) return false;
    if (filters.state !== "all" && deputy.state !== filters.state) return false;
    if (filters.band !== "all" && scoreBand(deputy.score.integrity) !== filters.band) return false;
    if (filters.spectrum !== "all" && spectrumOf(deputy.party) !== filters.spectrum) return false;
    if (query) {
      const haystack =
        `${deputy.name} ${deputy.civil_name ?? ""} ${deputy.party} ${deputy.state}`.toLowerCase();
      if (!haystack.includes(query)) return false;
    }
    return true;
  });
  return result.sort(SORTERS[filters.sort]);
}

export interface PartyStat {
  party: string;
  count: number;
  avgIntegrity: number;
  avgFiscalRatio: number;
  avgCeap: number;
  avgProductivity: number;
  totalExpenses: number;
}

export function partyStats(deputies: Deputy[]): PartyStat[] {
  const groups = new Map<string, Deputy[]>();
  for (const deputy of deputies) {
    const list = groups.get(deputy.party) ?? [];
    list.push(deputy);
    groups.set(deputy.party, list);
  }

  const stats: PartyStat[] = [];
  for (const [party, members] of groups) {
    const n = members.length;
    const sum = (fn: (d: Deputy) => number) => members.reduce((acc, d) => acc + fn(d), 0);
    stats.push({
      party,
      count: n,
      avgIntegrity: Math.round(sum((d) => d.score.integrity) / n),
      avgFiscalRatio: sum((d) => d.fiscal.overall_average_ratio ?? 0) / n,
      avgCeap: sum((d) => d.compensation.ceap?.year_to_date_reimbursed ?? 0) / n,
      avgProductivity: Math.round(sum((d) => d.performance.productivity_index ?? 0) / n),
      totalExpenses: sum((d) => d.fiscal.total_net_expenses ?? 0),
    });
  }
  return stats.sort((a, b) => b.count - a.count);
}

export interface HistogramBin {
  label: string;
  start: number;
  high: number;
  medium: number;
  low: number;
}

/** Score distribution in fixed 100-point bins, split by semantic band. */
export function scoreHistogram(deputies: Deputy[]): HistogramBin[] {
  const bins: HistogramBin[] = [];
  for (let start = 0; start < 1000; start += 100) {
    bins.push({
      label: `${start}–${start + 99}`,
      start,
      high: 0,
      medium: 0,
      low: 0,
    });
  }
  for (const deputy of deputies) {
    const score = Math.min(999, Math.max(0, deputy.score.integrity));
    const bin = bins[Math.floor(score / 100)];
    bin[scoreBand(deputy.score.integrity)] += 1;
  }
  return bins;
}

export function uniqueSorted(values: string[]): string[] {
  return [...new Set(values)].filter(Boolean).sort((a, b) => a.localeCompare(b, "pt-BR"));
}
