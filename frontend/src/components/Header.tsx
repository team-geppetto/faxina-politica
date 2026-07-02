import type { Database } from "../types";
import { type Office, OFFICES } from "../lib/data";
import { fmtDate } from "../lib/format";
import { ThemeToggle } from "./ThemeToggle";

interface Props {
  db: Database;
  office: Office;
  onOfficeChange: (office: Office) => void;
  /** Terceira opção do seletor de cargo — perfil factual, sem base de deputados/senadores. */
  presidentActive: boolean;
  onSelectPresident: () => void;
  /** Aba dedicada (Presidente) que não pertence ao seletor de cargo Câmara/Senado —
   * esconde os indicadores específicos de deputado/senador. */
  simplified?: boolean;
}

export function Header({
  db,
  office,
  onOfficeChange,
  presidentActive,
  onSelectPresident,
  simplified = false,
}: Props) {
  const legalOn = db.summary.legal_status === "ok";
  const votingOn = (db.summary.nominal_voting_count ?? 0) > 0;
  const sanctionsOn = db.summary.sanctions_status === "ok";
  const meta = OFFICES[office];
  const subject = office === "senado" ? "senadores" : "deputados federais";
  const matched = Number(db.summary.legal_matched_count ?? 0);
  const totalCount = Number(db.summary.deputy_count ?? db.deputies.length);
  // Sanções da Câmara: varredura completa do CEIS. Senado: a mesma lista CEIS aplicada
  // aos fornecedores do CEAPS (amostral) — rótulo honesto por cargo.
  const sanctionsLabel = sanctionsOn ? (office === "senado" ? "amostrais" : "completas") : "pendentes";

  return (
    <header className="header">
      <div className="header-top">
        <div className="brand">
          <span className="dot" />
          Score dos Políticos
        </div>
        <div className="header-top-right">
          <div className="office-switch" role="tablist" aria-label="Cargo">
            {(Object.keys(OFFICES) as Office[]).map((key) => (
              <button
                key={key}
                role="tab"
                aria-selected={!presidentActive && office === key}
                className={!presidentActive && office === key ? "active" : ""}
                onClick={() => onOfficeChange(key)}
              >
                {OFFICES[key].icon} {OFFICES[key].label}
              </button>
            ))}
            <button
              role="tab"
              aria-selected={presidentActive}
              className={presidentActive ? "active" : ""}
              onClick={onSelectPresident}
            >
              🇧🇷 Presidente
            </button>
          </div>
          <ThemeToggle />
        </div>
      </div>
      {simplified ? (
        <h1>Score dos Políticos · 🇧🇷 Presidente da República</h1>
      ) : (
        <>
          <h1>Score dos Políticos · {meta.label}</h1>
          <p className="lead">
            Score de Integridade (0–1000) de {subject} brasileiros, calculado de forma automatizada
            a partir de dados públicos — fiscal, jurídico, ineficiência e incoerência.
          </p>
          <div className="header-meta">
            <span className="chip">💸 Gastos {meta.quota} {db.year} · parcial (acum. no ano)</span>
            <span className="chip">🗳️ {meta.votingPeriod}</span>
            <span className="chip">🔄 Atualizado em {fmtDate(db.generated_at)}</span>
            <span className={`chip ${sanctionsOn ? "ok" : "off"}`}>
              <span className="led" /> Sanções {sanctionsLabel}
            </span>
            <span className={`chip ${votingOn ? "ok" : "off"}`}>
              <span className="led" /> Votações {votingOn ? "ativas" : "pendentes"}
            </span>
            <span className={`chip ${legalOn ? "ok" : "off"}`}>
              <span className="led" /> TSE {legalOn ? `${matched}/${totalCount}` : "pendente"}
            </span>
          </div>
        </>
      )}
    </header>
  );
}
