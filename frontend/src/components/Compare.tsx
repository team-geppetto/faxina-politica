import { useMemo, useState, type ReactNode } from "react";
import type { Database, Deputy } from "../types";
import { Avatar } from "./Avatar";
import { Gauge } from "./Gauge";
import { PillarBars } from "./PillarBars";
import { fmtCompactCurrency, fmtCurrency, fmtNumber, fmtPercent } from "../lib/format";
import { useOffice } from "../lib/office";

const MAX = 3;

function publicCost(deputy: Deputy): number {
  const epc = deputy.compensation?.estimated_public_cost ?? {};
  return Number(epc.annual_max_with_office_and_housing ?? 0);
}

function Row({ label, value }: { label: string; value: ReactNode }) {
  return (
    <div className="compare-row">
      <dt>{label}</dt>
      <dd>{value}</dd>
    </div>
  );
}

interface Props {
  db: Database;
  selectedIds: number[];
  onChange: (ids: number[]) => void;
  onOpen: (deputy: Deputy) => void;
}

export function Compare({ db, selectedIds, onChange, onOpen }: Props) {
  const office = useOffice();
  const sing = office.singular.toLowerCase();
  const [query, setQuery] = useState("");
  const byId = useMemo(() => new Map(db.deputies.map((d) => [d.id, d])), [db]);
  const selected = selectedIds
    .map((id) => byId.get(id))
    .filter((d): d is Deputy => Boolean(d));
  const full = selectedIds.length >= MAX;

  const suggestions = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (q.length < 2) return [];
    return db.deputies
      .filter((d) => !selectedIds.includes(d.id) && d.name.toLowerCase().includes(q))
      .slice(0, 7);
  }, [query, db, selectedIds]);

  const add = (deputy: Deputy) => {
    if (full || selectedIds.includes(deputy.id)) return;
    onChange([...selectedIds, deputy.id]);
    setQuery("");
  };
  const remove = (id: number) => onChange(selectedIds.filter((x) => x !== id));

  return (
    <div className="compare panel-grid">
      <section className="panel span-2">
        <h2>Comparar {office.plural.toLowerCase()}</h2>
        <p className="panel-sub">
          Escolha até {MAX} {office.plural.toLowerCase()} para ver, lado a lado, score, pilares,
          custo e desempenho. O link reflete a seleção (compartilhável).
        </p>
        <div className="compare-picker">
          <div className="search">
            <input
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder={
                full
                  ? "Limite de 3 atingido — remova um para trocar"
                  : `Buscar ${sing} para adicionar…`
              }
              disabled={full}
              aria-label={`Buscar ${sing} para comparar`}
            />
            {suggestions.length > 0 && (
              <ul className="autocomplete">
                {suggestions.map((deputy) => (
                  <li key={deputy.id}>
                    <button type="button" onClick={() => add(deputy)}>
                      <span className="ac-name">{deputy.name}</span>
                      <span className="ac-meta">
                        {deputy.party} · {deputy.state}
                      </span>
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>
          {selectedIds.length > 0 && (
            <button type="button" className="compare-clear" onClick={() => onChange([])}>
              Limpar
            </button>
          )}
        </div>
      </section>

      {selected.length === 0 ? (
        <section className="panel span-2">
          <p className="muted">
            Nenhum deputado selecionado. Use a busca acima para adicionar até {MAX}.
          </p>
        </section>
      ) : (
        <div className="compare-cols" style={{ ["--cols" as string]: String(selected.length) }}>
          {selected.map((deputy) => (
            <div className="panel compare-col" key={deputy.id}>
              <button
                type="button"
                className="compare-remove"
                onClick={() => remove(deputy.id)}
                aria-label={`Remover ${deputy.name} da comparação`}
              >
                ✕
              </button>
              <div className="compare-head">
                <Avatar
                  id={deputy.id}
                  src={deputy.photo_url}
                  name={deputy.name}
                  className="compare-avatar"
                />
                <strong>{deputy.name}</strong>
                <span className="muted">
                  {deputy.party} · {deputy.state}
                </span>
              </div>
              <Gauge score={deputy.score.integrity} size={180} />
              <dl className="compare-stats">
                <Row label="Custo público/ano (estim.)" value={fmtCompactCurrency(publicCost(deputy))} />
                <Row
                  label="Gasto CEAP no ano (parcial)"
                  value={fmtCurrency(deputy.fiscal.total_net_expenses)}
                />
                <Row label="Ausência em votações" value={fmtPercent(deputy.voting.absence_rate)} />
                <Row
                  label="Divergência do partido"
                  value={fmtPercent(deputy.voting.party_divergence_rate)}
                />
                <Row
                  label="Proposições viraram lei"
                  value={fmtNumber(deputy.legislative?.became_law ?? 0)}
                />
              </dl>
              <PillarBars score={deputy.score} compact />
              <button type="button" className="compare-open" onClick={() => onOpen(deputy)}>
                Ver card completo →
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
