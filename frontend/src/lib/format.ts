const currency = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
  maximumFractionDigits: 0,
});

const currencyCents = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
});

const number = new Intl.NumberFormat("pt-BR");

const percent = new Intl.NumberFormat("pt-BR", {
  style: "percent",
  maximumFractionDigits: 1,
});

export const fmtCurrency = (value: number | null | undefined) =>
  currency.format(Number(value ?? 0));

export const fmtCurrencyCents = (value: number | null | undefined) =>
  currencyCents.format(Number(value ?? 0));

export const fmtNumber = (value: number | null | undefined) => number.format(Number(value ?? 0));

const compactCurrency = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
  notation: "compact",
  maximumFractionDigits: 1,
});

/** Compact currency for tight labels, e.g. "R$ 3,2 mi". */
export const fmtCompactCurrency = (value: number | null | undefined) =>
  compactCurrency.format(Number(value ?? 0));

export const fmtPercent = (ratio: number | null | undefined) =>
  ratio == null ? "—" : percent.format(ratio);

/** Ratio of 1.0 = on the average; render as e.g. "+50%" / "-20%". */
export const fmtRatioDelta = (ratio: number | null | undefined) => {
  if (ratio == null) return "—";
  const delta = ratio - 1;
  const sign = delta > 0 ? "+" : "";
  return `${sign}${percent.format(delta)}`;
};

/** Trunca rótulos longos (sigla de partido no eixo Y de gráficos) para caber em espaços
 * estreitos (mobile) sem estourar o container — ex. "REPUBLICANOS" -> "REPUBLIC…". */
export const truncateLabel = (value: string, maxChars = 9): string =>
  value.length > maxChars ? `${value.slice(0, maxChars - 1)}…` : value;

export const fmtDate = (iso: string | null | undefined) => {
  if (!iso) return "—";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return date.toLocaleDateString("pt-BR", { day: "2-digit", month: "long", year: "numeric" });
};

const NAME_PARTICLES = new Set(["de", "da", "do", "das", "dos", "e"]);

/** "LUIZ INÁCIO LULA DA SILVA" -> "Luiz Inácio Lula da Silva" (dados do TSE vêm em caixa alta). */
export const titleCaseName = (value: string | null | undefined): string => {
  if (!value) return "";
  return value
    .toLowerCase()
    .split(" ")
    .map((word, index) =>
      index > 0 && NAME_PARTICLES.has(word)
        ? word
        : word.charAt(0).toUpperCase() + word.slice(1),
    )
    .join(" ");
};
