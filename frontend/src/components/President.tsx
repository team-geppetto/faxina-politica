import { useEffect, useState } from "react";
import type { PresidentData, Proposition } from "../types";
import { loadPresident } from "../lib/president";
import { Avatar } from "./Avatar";
import { InfoNote } from "./InfoNote";
import { fmtCurrency, fmtNumber, titleCaseName } from "../lib/format";
import { OUTCOME_LABELS, groupByOutcome } from "../lib/propositions";

function Stat({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div className="stat-row">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function MpGroup({ outcome, items }: { outcome: string; items: Proposition[] }) {
  return (
    <details className="laws">
      <summary>
        {OUTCOME_LABELS[outcome] ?? "Medidas Provisórias"} · {fmtNumber(items.length)}
      </summary>
      <ul className="laws-list">
        {items.map((mp) => (
          <li key={mp.id}>
            <a href={mp.url} target="_blank" rel="noopener noreferrer">
              <strong>
                MPV {mp.numero}/{mp.ano}
              </strong>
              {mp.theme ? <span className="laws-theme"> {mp.theme}</span> : null}
            </a>
            {mp.ementa ? <span className="laws-ementa">{mp.ementa}</span> : null}
          </li>
        ))}
      </ul>
    </details>
  );
}

export function President() {
  const [data, setData] = useState<PresidentData | null | undefined>(undefined);

  useEffect(() => {
    loadPresident().then(setData);
  }, []);

  if (data === undefined) {
    return (
      <p className="panel-sub" style={{ padding: "1rem" }}>
        Carregando…
      </p>
    );
  }

  if (data === null) {
    return (
      <div className="panel-grid">
        <section className="panel span-2">
          <h2>Perfil do Presidente indisponível</h2>
          <p className="panel-sub">
            Rode o ETL <code>extract-president</code> para gerar <code>data/president.json</code>.
          </p>
        </section>
      </div>
    );
  }

  const { profile, compensation, executive_production: prod, term_years } = data;
  const apto = (profile.candidacy_status ?? "").trim().toUpperCase() === "APTO";
  const termLabel = `${term_years[0]}–${term_years[term_years.length - 1]}`;
  const displayName = titleCaseName(profile.name);
  const displayBallotName = titleCaseName(profile.ballot_name) || displayName;

  return (
    <div className="president panel-grid">
      <section className="panel span-2">
        <div className="president-head">
          <Avatar src="photos/president.jpg" name={displayName || "Presidente"} />
          <div className="president-head-info">
            <h2>{displayBallotName || "Presidente da República"}</h2>
            <div className="muted">
              {profile.party} · {displayName}
            </div>
          </div>
          <span className={apto ? "badge-apto" : "badge-inapto"}>
            {profile.candidacy_status ?? "—"}
          </span>
        </div>
        <InfoNote>
          Perfil <strong>factual, sem score</strong> — o Presidente é um único titular (n=1), sem
          pares para normalizar por percentil, e não tem CEAP/CEAPS nem votações nominais (não vota
          em plenário). Elegibilidade da eleição de <strong>{profile.election_year}</strong> (TSE);
          mandato <strong>{termLabel}</strong>.
        </InfoNote>
      </section>

      <section className="panel">
        <h2>Subsídio mensal</h2>
        <p className="stat-num" style={{ marginBottom: 8 }}>
          {fmtCurrency(compensation.monthly_salary)}
        </p>
        <p className="note muted">{compensation.source_note}</p>
      </section>

      <section className="panel">
        <h2>Medidas Provisórias ({termLabel})</h2>
        <Stat label="Emitidas" value={fmtNumber(prod.issued)} />
        <Stat label="🏛️ Viraram lei" value={fmtNumber(prod.became_law)} />
        <Stat label="⏳ Em tramitação" value={fmtNumber(prod.pending)} />
        <Stat label="🗄️ Arquivadas" value={fmtNumber(prod.archived)} />
        <Stat label="❌ Rejeitadas" value={fmtNumber(prod.rejected)} />
      </section>

      {prod.propositions.length > 0 && (
        <section className="panel span-2">
          <h2>Quais MPs — não só quantas</h2>
          <p className="note muted">
            Quantidade não é qualidade: leia a ementa e julgue. O portal não rotula uma MP como boa
            ou ruim — mostra os fatos.
          </p>
          <div className="laws-groups">
            {groupByOutcome(prod.propositions).map(([outcome, items]) => (
              <MpGroup key={outcome} outcome={outcome} items={items} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
