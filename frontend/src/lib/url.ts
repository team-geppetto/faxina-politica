import { DEFAULT_FILTERS, type Filters, type Office, type SortKey } from "./data";
import type { ScoreBand } from "../types";
import type { Spectrum } from "./spectrum";

const OFFICES_LIST: Office[] = ["camara", "senado"];

export type Tab =
  | "panel"
  | "deputies"
  | "parties"
  | "rankings"
  | "compare"
  | "story"
  | "electoral"
  | "president"
  | "method";

export interface ElectoralSelection {
  pos: string | null;
  uf: string | null;
  cand: string | null;
}

export interface UrlState {
  filters: Filters;
  tab: Tab;
  depId: number | null;
  compareIds: number[];
  electoral: ElectoralSelection;
  office: Office;
}

const TABS: Tab[] = [
  "panel",
  "deputies",
  "parties",
  "rankings",
  "compare",
  "story",
  "electoral",
  "president",
  "method",
];
const MAX_COMPARE = 3;
const BANDS: (ScoreBand | "all")[] = ["all", "high", "medium", "low"];
const SPECTRA: (Spectrum | "all")[] = ["all", "left", "center", "right", "unknown"];
const SORTS: SortKey[] = [
  "integrity_desc",
  "integrity_asc",
  "expenses_desc",
  "productivity_desc",
  "absence_desc",
  "penalty_desc",
];

function pick<T extends string>(value: string | null, allowed: T[], fallback: T): T {
  return value && (allowed as string[]).includes(value) ? (value as T) : fallback;
}

/** Lê o estado (filtros, aba, deputado aberto) a partir do hash da URL. */
export function parseHash(): UrlState {
  const raw = (typeof window !== "undefined" ? window.location.hash : "").replace(/^#/, "");
  const [path, query = ""] = raw.split("?");
  const depMatch = path.match(/\/deputado\/(\d+)/);
  const depId = depMatch ? Number(depMatch[1]) : null;
  const p = new URLSearchParams(query);
  const compareIds = (p.get("cmp") ?? "")
    .split(",")
    .map((value) => Number(value))
    .filter((value) => Number.isInteger(value) && value > 0)
    .slice(0, MAX_COMPARE);
  return {
    depId,
    compareIds,
    office: pick(p.get("office"), OFFICES_LIST, "camara"),
    electoral: {
      pos: p.get("epos") || null,
      uf: p.get("euf") || null,
      cand: p.get("ecand") || null,
    },
    tab: pick(p.get("tab"), TABS, "panel"),
    filters: {
      ...DEFAULT_FILTERS,
      query: p.get("q") ?? "",
      party: p.get("party") ?? "all",
      state: p.get("uf") ?? "all",
      band: pick(p.get("band"), BANDS, "all"),
      spectrum: pick(p.get("spectrum"), SPECTRA, "all"),
      sort: pick(p.get("sort"), SORTS, DEFAULT_FILTERS.sort),
    },
  };
}

/** Constrói o hash (compartilhável) a partir do estado atual — só inclui o que não é padrão. */
export function buildHash({ filters, tab, depId, compareIds, electoral, office }: UrlState): string {
  const p = new URLSearchParams();
  if (office !== "camara") p.set("office", office);
  if (filters.query) p.set("q", filters.query);
  if (filters.party !== "all") p.set("party", filters.party);
  if (filters.state !== "all") p.set("uf", filters.state);
  if (filters.band !== "all") p.set("band", filters.band);
  if (filters.spectrum !== "all") p.set("spectrum", filters.spectrum);
  if (filters.sort !== DEFAULT_FILTERS.sort) p.set("sort", filters.sort);
  if (compareIds.length) p.set("cmp", compareIds.join(","));
  if (tab === "electoral") {
    if (electoral.pos) p.set("epos", electoral.pos);
    if (electoral.uf) p.set("euf", electoral.uf);
    if (electoral.cand) p.set("ecand", electoral.cand);
  }
  if (tab !== "panel") p.set("tab", tab);
  const qs = p.toString();
  const path = depId != null ? `/deputado/${depId}` : "/";
  return `#${path}${qs ? `?${qs}` : ""}`;
}
