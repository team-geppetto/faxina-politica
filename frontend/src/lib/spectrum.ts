// Classificação ideológica (esquerda/centro/direita) por partido.
//
// ⚠️ EDITORIAL E APROXIMADA: o espectro político é contestado e vários partidos
// brasileiros (sobretudo o "centrão") são ideologicamente fluidos. Este mapa segue
// agrupamentos usuais da ciência política / cobertura jornalística e serve só para
// leitura visual — não é um juízo oficial. Partidos não mapeados ficam "Indefinido".

export type Spectrum = "left" | "center" | "right" | "unknown";

export const SPECTRUM_LABELS: Record<Spectrum, string> = {
  left: "Esquerda",
  center: "Centro",
  right: "Direita",
  unknown: "Indefinido",
};

export const SPECTRUM_COLORS: Record<Spectrum, string> = {
  left: "#e11d48", // vermelho
  center: "#8b5cf6", // violeta
  right: "#2563eb", // azul
  unknown: "#94a3b8", // cinza
};

export const SPECTRUM_ORDER: Spectrum[] = ["left", "center", "right", "unknown"];

// Chaves canônicas (maiúsculas, sem acento). Inclui variações de sigla.
const PARTY_SPECTRUM: Record<string, Spectrum> = {
  // Esquerda
  PT: "left",
  PSOL: "left",
  PCDOB: "left",
  PV: "left",
  PDT: "left",
  REDE: "left",
  PSB: "left",
  UP: "left",
  PCB: "left",
  PCO: "left",
  // Centro
  MDB: "center",
  PSDB: "center",
  CIDADANIA: "center",
  PODE: "center",
  PODEMOS: "center",
  PSD: "center",
  AVANTE: "center",
  SOLIDARIEDADE: "center",
  SDD: "center",
  // Direita
  PL: "right",
  PP: "right",
  REPUBLICANOS: "right",
  UNIAO: "right",
  "UNIAO BRASIL": "right",
  PSC: "right",
  PTB: "right",
  NOVO: "right",
  PRTB: "right",
  PATRIOTA: "right",
  DC: "right",
  PMN: "right",
  AGIR: "right",
  PRD: "right",
  PSL: "right",
};

function canon(party: string | null | undefined): string {
  return (party ?? "")
    .normalize("NFKD")
    .replace(/[̀-ͯ]/g, "")
    .toUpperCase()
    .trim();
}

export function spectrumOf(party: string | null | undefined): Spectrum {
  return PARTY_SPECTRUM[canon(party)] ?? "unknown";
}
