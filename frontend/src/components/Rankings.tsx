import { useMemo } from "react";
import type { Database, Deputy } from "../types";
import { Avatar } from "./Avatar";
import { useOffice } from "../lib/office";
import { fmtCurrency, fmtNumber, fmtPercent } from "../lib/format";

/** Forma mínima dos itens em `db.rankings[*]` que esta aba consome. */
interface RankingItem {
  deputy_id: number;
  name: string;
  party: string;
  state: string;
  integrity_score: number;
  total_net_expenses?: number;
  recess_expenses?: number;
  total_penalty?: number;
  absence_rate?: number | null;
  party_divergence_rate?: number | null;
}

interface Board {
  /** Chave em `db.rankings` ou identificador do board derivado. */
  key: string;
  title: string;
  hint: string;
  /** Texto da métrica destacada à direita de cada linha. */
  metric: (item: RankingItem, deputy: Deputy | undefined) => string;
  /** Board derivado de `db.deputies` (sem novo ETL), quando não vem de `db.rankings`. */
  derive?: (db: Database) => RankingItem[];
}

const TOP_N = 10;

const BOARDS: Board[] = [
  {
    key: "highest_total_expenses",
    title: "💸 Maiores gastos (CEAP)",
    hint: "Cota parlamentar reembolsada, acumulada no ano (parcial).",
    metric: (item) => fmtCurrency(item.total_net_expenses),
  },
  {
    key: "highest_recess_expenses",
    title: "🏖️ Maiores gastos no recesso",
    hint: "Despesas da cota durante os recessos constitucionais.",
    metric: (item) => fmtCurrency(item.recess_expenses),
  },
  {
    key: "became_law",
    title: "🏛️ Mais proposições viraram lei",
    hint: "Proposições de autoria que viraram norma (legislatura 2023–2026).",
    metric: (_item, deputy) => `${fmtNumber(deputy?.legislative?.became_law ?? 0)} leis`,
    derive: (db) =>
      [...db.deputies]
        .filter((deputy) => (deputy.legislative?.became_law ?? 0) > 0)
        .sort((a, b) => (b.legislative?.became_law ?? 0) - (a.legislative?.became_law ?? 0))
        .map((deputy) => ({
          deputy_id: deputy.id,
          name: deputy.name,
          party: deputy.party,
          state: deputy.state,
          integrity_score: deputy.score.integrity,
        })),
  },
  {
    key: "lowest_integrity_score",
    title: "📉 Menores scores de integridade",
    hint: "Score de 0 a 1000 — quanto menor, mais penalidades acumuladas.",
    metric: (item) => `${fmtNumber(item.integrity_score)} / 1000`,
  },
  {
    key: "highest_total_penalty",
    title: "⚠️ Maiores penalidades totais",
    hint: "Soma das deduções de todos os pilares do score.",
    metric: (item) => `−${fmtNumber(item.total_penalty)} pts`,
  },
  {
    key: "highest_absence_rate",
    title: "🚪 Maiores ausências em votações",
    hint: "Votações nominais de plenário sem voto registrado (ano-base, proxy de ausência).",
    metric: (item) => fmtPercent(item.absence_rate),
  },
  {
    key: "highest_party_divergence",
    title: "🧭 Maior divergência do partido",
    hint: "Votos contrários à orientação oficial do partido/bloco.",
    metric: (item) => fmtPercent(item.party_divergence_rate),
  },
];

export function Rankings({ db, onSelect }: { db: Database; onSelect: (deputy: Deputy) => void }) {
  const office = useOffice();
  const byId = useMemo(
    () => new Map(db.deputies.map((deputy) => [deputy.id, deputy])),
    [db],
  );

  return (
    <div className="rankings panel-grid">
      <section className="panel span-2">
        <h2>Rankings</h2>
        <p className="panel-sub">
          Destaques calculados sobre{" "}
          <strong>
            {db.deputies.length === 1 ? "o" : "todos os"} {db.deputies.length}{" "}
            {office.plural.toLowerCase()}
          </strong>{" "}
          — não seguem os filtros acima. Períodos: gastos e recesso do ano-base {db.year}{" "}
          <strong>(parcial)</strong>; votações de {db.year}; produção legislativa da legislatura
          2023–2026. Clique em um nome para abrir o perfil completo.
        </p>
      </section>

      {BOARDS.map((board) => {
        const items = (
          board.derive
            ? board.derive(db)
            : ((db.rankings[board.key] as RankingItem[] | undefined) ?? [])
        ).slice(0, TOP_N);
        if (items.length === 0) return null;

        return (
          <section className="panel ranking-card" key={board.key}>
            <h3 className="ranking-title">{board.title}</h3>
            <p className="ranking-hint">{board.hint}</p>
            <ol className="ranking-list">
              {items.map((item, index) => {
                const deputy = byId.get(item.deputy_id);
                return (
                  <li key={item.deputy_id}>
                    <button
                      type="button"
                      className="ranking-row"
                      onClick={() => deputy && onSelect(deputy)}
                      disabled={!deputy}
                    >
                      <span className="ranking-pos">{index + 1}</span>
                      <Avatar
                        id={item.deputy_id}
                        src={deputy?.photo_url ?? null}
                        name={item.name}
                        className="ranking-avatar"
                      />
                      <span className="ranking-info">
                        <span className="ranking-name">{item.name}</span>
                        <span className="ranking-sub">
                          {item.party} · {item.state}
                        </span>
                      </span>
                      <span className="ranking-metric">{board.metric(item, deputy)}</span>
                    </button>
                  </li>
                );
              })}
            </ol>
          </section>
        );
      })}
    </div>
  );
}
