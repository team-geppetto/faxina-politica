// Agrupamento EDITORIAL dos temas oficiais da Câmara em grandes áreas de interesse
// público. Os TEMAS são um dado factual (classificação oficial da Câmara); este
// mapeamento em "áreas" é uma leitura editorial, transparente e versionada — serve
// só para organização visual e NÃO entra no cálculo do score.

export interface Area {
  label: string;
  color: string;
}

export const AREA_DISCLAIMER =
  "Agrupamento editorial e aproximado de temas oficiais da Câmara em áreas — para leitura, " +
  "não é classificação oficial e não afeta o score.";

const AREAS: Record<string, Area> = {
  social: { label: "Social", color: "#22c55e" },
  rights: { label: "Direitos & Justiça", color: "#e11d48" },
  security: { label: "Segurança", color: "#64748b" },
  economy: { label: "Econômico", color: "#f59e0b" },
  infra: { label: "Infraestrutura", color: "#0ea5e9" },
  environment: { label: "Meio ambiente", color: "#10b981" },
  governance: { label: "Gestão pública", color: "#8b5cf6" },
  other: { label: "Outros", color: "#94a3b8" },
};

// Regras por palavra-chave no nome do tema (robusto a variações da lista oficial).
const RULES: { key: keyof typeof AREAS; terms: string[] }[] = [
  { key: "social", terms: ["saúde", "educação", "previdência", "assistência", "trabalho", "esporte", "cultura", "turismo"] },
  { key: "rights", terms: ["direitos", "penal", "consumidor", "justiça", "minorias"] },
  { key: "security", terms: ["defesa", "segurança"] },
  { key: "economy", terms: ["economia", "finanças", "orçamento", "indústria", "comércio", "agricultura", "tribut"] },
  { key: "infra", terms: ["transporte", "viação", "mobilidade", "cidades", "urbano", "energia", "comunicaç", "recursos hídricos", "minera"] },
  { key: "environment", terms: ["meio ambiente", "ambiental", "sustentável"] },
  { key: "governance", terms: ["administração pública", "política", "legislativo", "estrutura", "relações internacionais"] },
];

export function themeArea(theme: string): Area {
  const t = theme.toLowerCase();
  for (const rule of RULES) {
    if (rule.terms.some((term) => t.includes(term))) return AREAS[rule.key];
  }
  return AREAS.other;
}

/** Área predominante a partir de temas {theme, count} (editorial). */
export function dominantArea(themes: { theme: string; count: number }[]): Area | null {
  if (!themes.length) return null;
  const tally = new Map<string, { area: Area; count: number }>();
  for (const { theme, count } of themes) {
    const area = themeArea(theme);
    const entry = tally.get(area.label) ?? { area, count: 0 };
    entry.count += count;
    tally.set(area.label, entry);
  }
  return [...tally.values()].sort((a, b) => b.count - a.count)[0].area;
}
