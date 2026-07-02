import { useRef, useState } from "react";
import type { Filters as FiltersState, SortKey } from "../lib/data";
import { useOffice } from "../lib/office";
import { type Spectrum } from "../lib/spectrum";
import type { Deputy, ScoreBand } from "../types";

interface Props {
  filters: FiltersState;
  parties: string[];
  states: string[];
  deputies: Deputy[];
  onPick: (deputy: Deputy) => void;
  resultCount: number;
  totalCount: number;
  onChange: (next: Partial<FiltersState>) => void;
}

const SORT_OPTIONS: { value: SortKey; label: string }[] = [
  { value: "integrity_desc", label: "Maior integridade" },
  { value: "integrity_asc", label: "Menor integridade" },
  { value: "penalty_desc", label: "Maior penalidade" },
  { value: "expenses_desc", label: "Maior gasto CEAP" },
  { value: "productivity_desc", label: "Maior produtividade" },
  { value: "absence_desc", label: "Maior ausência" },
];

const BAND_OPTIONS: { value: ScoreBand | "all"; label: string }[] = [
  { value: "all", label: "Todas as faixas" },
  { value: "high", label: "🟢 Alta (800+)" },
  { value: "medium", label: "🟡 Alerta (500–799)" },
  { value: "low", label: "🔴 Crítico (<500)" },
];

const SPECTRUM_OPTIONS: { value: Spectrum | "all"; label: string }[] = [
  { value: "all", label: "Todas orientações" },
  { value: "left", label: "🟥 Esquerda" },
  { value: "center", label: "🟪 Centro" },
  { value: "right", label: "🟦 Direita" },
  { value: "unknown", label: "⬜ Indefinido" },
];

export function Filters({
  filters,
  parties,
  states,
  deputies,
  onPick,
  resultCount,
  totalCount,
  onChange,
}: Props) {
  const office = useOffice();
  const [focused, setFocused] = useState(false);
  const blurTimer = useRef<number>();

  const query = filters.query.trim().toLowerCase();
  const suggestions =
    focused && query.length >= 2
      ? deputies
          .filter((d) =>
            `${d.name} ${d.civil_name ?? ""} ${d.party} ${d.state}`.toLowerCase().includes(query),
          )
          .slice(0, 7)
      : [];

  const choose = (deputy: Deputy) => {
    setFocused(false);
    onPick(deputy);
  };

  return (
    <div className="filters">
      <div className="search">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor"
             strokeWidth="2">
          <circle cx="11" cy="11" r="7" />
          <line x1="21" y1="21" x2="16.65" y2="16.65" />
        </svg>
        <input
          type="search"
          placeholder="Buscar por nome, partido ou UF…"
          value={filters.query}
          onChange={(event) => onChange({ query: event.target.value })}
          onFocus={() => setFocused(true)}
          onBlur={() => {
            blurTimer.current = window.setTimeout(() => setFocused(false), 120);
          }}
          onKeyDown={(event) => {
            if (event.key === "Escape") setFocused(false);
            else if (event.key === "Enter" && suggestions[0]) choose(suggestions[0]);
          }}
          role="combobox"
          aria-expanded={suggestions.length > 0}
          aria-autocomplete="list"
        />
        {suggestions.length > 0 && (
          <ul className="autocomplete" role="listbox">
            {suggestions.map((d) => (
              <li key={d.id}>
                <button
                  type="button"
                  role="option"
                  aria-selected={false}
                  onMouseDown={() => {
                    window.clearTimeout(blurTimer.current);
                  }}
                  onClick={() => choose(d)}
                >
                  <span className="ac-name">{d.name}</span>
                  <span className="ac-meta">
                    {d.party} · {d.state}
                  </span>
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>

      <select value={filters.party} onChange={(event) => onChange({ party: event.target.value })}>
        <option value="all">Todos os partidos</option>
        {parties.map((party) => (
          <option key={party} value={party}>{party}</option>
        ))}
      </select>

      <select value={filters.state} onChange={(event) => onChange({ state: event.target.value })}>
        <option value="all">Todas as UFs</option>
        {states.map((state) => (
          <option key={state} value={state}>{state}</option>
        ))}
      </select>

      <select
        value={filters.band}
        onChange={(event) => onChange({ band: event.target.value as ScoreBand | "all" })}
      >
        {BAND_OPTIONS.map((option) => (
          <option key={option.value} value={option.value}>{option.label}</option>
        ))}
      </select>

      <select
        value={filters.spectrum}
        onChange={(event) => onChange({ spectrum: event.target.value as Spectrum | "all" })}
      >
        {SPECTRUM_OPTIONS.map((option) => (
          <option key={option.value} value={option.value}>{option.label}</option>
        ))}
      </select>

      <select
        value={filters.sort}
        onChange={(event) => onChange({ sort: event.target.value as SortKey })}
      >
        {SORT_OPTIONS.map((option) => (
          <option key={option.value} value={option.value}>{option.label}</option>
        ))}
      </select>

      <div className="filters-count">
        Exibindo <strong>{resultCount}</strong> de {totalCount} {office.plural.toLowerCase()}
      </div>
    </div>
  );
}
