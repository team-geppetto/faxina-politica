import { useEffect, useState } from "react";
import type { Deputy, Proposition, VoteRecord } from "../types";
import { fmtCurrency, fmtDate, fmtNumber, fmtPercent, fmtRatioDelta } from "../lib/format";
import { Avatar } from "./Avatar";
import { Gauge } from "./Gauge";
import { PillarBars } from "./PillarBars";
import { useToast } from "./Toast";
import { useOffice } from "../lib/office";
import type { OfficeMeta } from "../lib/data";
import { exportDeputyImage } from "../lib/shareImage";
import { AREA_DISCLAIMER, dominantArea } from "../lib/themeAreas";
import { OUTCOME_LABELS, groupByOutcome, loadPropositions } from "../lib/propositions";
import { RECESS_SIGNAL_LABELS, loadVotes, voteClass } from "../lib/votes";

interface Props {
  deputy: Deputy;
  emendasYear?: number | null;
  onClose: () => void;
}

function PropositionGroup({ outcome, items }: { outcome: string; items: Proposition[] }) {
  return (
    <details className="laws">
      <summary>
        {OUTCOME_LABELS[outcome] ?? "Proposições"} · {fmtNumber(items.length)}
      </summary>
      <ul className="laws-list">
        {items.map((prop) => (
          <li key={prop.id}>
            <a href={prop.url} target="_blank" rel="noopener noreferrer">
              <strong>
                {prop.type}
                {prop.ano ? ` · ${prop.ano}` : ""}
              </strong>
              {prop.theme ? <span className="laws-theme"> {prop.theme}</span> : null}
            </a>
            {prop.ementa ? <span className="laws-ementa">{prop.ementa}</span> : null}
          </li>
        ))}
      </ul>
    </details>
  );
}

/** Carrega sob demanda a lista completa de proposições de autoria e agrupa por desfecho. */
function AuthoredPropositions({ deputyId, total }: { deputyId: number; total: number }) {
  const [props, setProps] = useState<Proposition[] | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setProps(null); // troca de deputado → recarrega sob demanda
  }, [deputyId]);

  if (total === 0) return null;

  if (props === null) {
    return (
      <button
        type="button"
        className="laws-load"
        disabled={loading}
        onClick={async () => {
          setLoading(true);
          try {
            setProps(await loadPropositions(deputyId));
          } catch {
            setProps([]);
          } finally {
            setLoading(false);
          }
        }}
      >
        {loading ? "⏳ Carregando…" : `📜 Ver as ${fmtNumber(total)} proposições de autoria`}
      </button>
    );
  }

  if (props.length === 0) {
    return <p className="note muted">Lista de proposições indisponível para este perfil.</p>;
  }

  return (
    <div className="laws-groups">
      <p className="note muted">
        Quantidade não é qualidade: leia a ementa e julgue. O portal não rotula uma proposição como
        boa ou ruim — mostra os fatos.
      </p>
      {groupByOutcome(props).map(([outcome, items]) => (
        <PropositionGroup key={outcome} outcome={outcome} items={items} />
      ))}
    </div>
  );
}

/** Carrega sob demanda o histórico de votação nominal (data/votes[_senado]/<id>.json). */
function VoteHistory({
  deputyId,
  office,
  singular,
}: {
  deputyId: number;
  office: OfficeMeta;
  singular: string;
}) {
  const [votes, setVotes] = useState<VoteRecord[] | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setVotes(null); // troca de perfil → recarrega sob demanda
  }, [deputyId]);

  if (votes === null) {
    return (
      <button
        type="button"
        className="laws-load"
        disabled={loading}
        onClick={async () => {
          setLoading(true);
          try {
            setVotes(await loadVotes(deputyId, office));
          } catch {
            setVotes([]);
          } finally {
            setLoading(false);
          }
        }}
      >
        {loading ? "⏳ Carregando…" : "🗳️ Ver o histórico de votação nominal"}
      </button>
    );
  }

  if (votes.length === 0) {
    return (
      <p className="note muted">
        Histórico de votação nominal indisponível para este {singular}.
      </p>
    );
  }

  return (
    <ul className="votes-list">
      {votes.map((v, index) => (
        <li key={index}>
          <div className="vote-meta">
            <span>{fmtDate(v.date)}</span>
            <span className={`vote-tag ${voteClass(v.vote)}`}>{v.vote}</span>
            {v.result && <span className="muted">· {v.result}</span>}
          </div>
          {v.matter && <strong className="vote-matter">{v.matter}</strong>}
          {v.description && <span className="vote-desc">{v.description}</span>}
          {v.ementa && <span className="laws-ementa">{v.ementa}</span>}
        </li>
      ))}
    </ul>
  );
}

function Stat({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div className="stat-row">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

export function DeputyDetail({ deputy, emendasYear, onClose }: Props) {
  const { notify } = useToast();
  const office = useOffice();
  const sing = office.singular.toLowerCase();
  const [saving, setSaving] = useState(false);
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => event.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    document.body.style.overflow = "hidden";
    return () => {
      window.removeEventListener("keydown", onKey);
      document.body.style.overflow = "";
    };
  }, [onClose]);

  const { fiscal, voting, legal, compensation, performance, legislative, emendas } = deputy;

  return (
    <div className="overlay" onClick={onClose}>
      <div className="modal" onClick={(event) => event.stopPropagation()}>
        <div className="modal-head">
          <Avatar id={deputy.id} src={deputy.photo_url} name={deputy.name} />
          <div>
            <h2>{deputy.name}</h2>
            <div className="muted">
              {deputy.party} · {deputy.state}
              {deputy.civil_name ? ` · ${deputy.civil_name}` : ""}
            </div>
          </div>
          <div className="modal-actions">
            <button
              className="copy-link"
              onClick={async () => {
                try {
                  await navigator.clipboard.writeText(window.location.href);
                  notify(`🔗 Link do ${sing} copiado!`);
                } catch {
                  notify("Não foi possível copiar o link.");
                }
              }}
              aria-label={`Copiar link do ${sing}`}
            >
              🔗 Copiar link
            </button>
            <button
              className="copy-link"
              disabled={saving}
              onClick={async () => {
                setSaving(true);
                try {
                  await exportDeputyImage(deputy);
                  notify("📷 Imagem do card salva!");
                } catch {
                  notify("Não foi possível gerar a imagem.");
                } finally {
                  setSaving(false);
                }
              }}
              aria-label={`Salvar card do ${sing} como imagem`}
            >
              {saving ? "⏳ Gerando…" : "📷 Salvar imagem"}
            </button>
            <button className="close" onClick={onClose} aria-label="Fechar">
              ✕
            </button>
          </div>
        </div>

        <div className="modal-body">
          <div>
            <Gauge score={deputy.score.integrity} />
            <div className="detail-section" style={{ marginTop: 18 }}>
              <h3>Onde os pontos foram perdidos</h3>
              <PillarBars score={deputy.score} />
              <p className="note">
                1000 − {deputy.score.total_penalty} de penalidades = {deputy.score.integrity}.
              </p>
            </div>
          </div>

          <div>
            <div className="detail-section">
              <h3>Risco Fiscal</h3>
              <Stat label="Gasto CEAP no ano" value={fmtCurrency(fiscal.total_net_expenses)} />
              <Stat label="vs. média geral" value={fmtRatioDelta(fiscal.overall_average_ratio)} />
              <Stat label="vs. média da UF" value={fmtRatioDelta(fiscal.state_average_ratio)} />
              <Stat label="vs. média do partido" value={fmtRatioDelta(fiscal.party_average_ratio)} />
              <Stat
                label="Concentração no maior fornecedor"
                value={fmtPercent(fiscal.top_supplier_share)}
              />
              {fiscal.sanction_evidence.length > 0 && (
                <div className="evidence">
                  ⚠️ {fiscal.sanctioned_supplier_count} fornecedor(es) sancionado(s):
                  {fiscal.sanction_evidence.slice(0, 3).map((evidence) => (
                    <div key={evidence.supplier_tax_id}>
                      • {evidence.supplier_name ?? evidence.supplier_tax_id} —{" "}
                      {fmtCurrency(evidence.total_net_expenses)}
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div className="detail-section">
              <h3>Votações nominais</h3>
              {voting.has_sufficient_sample ? (
                <>
                  <Stat label="Votações nominais" value={fmtNumber(voting.nominal_voting_count)} />
                  <Stat label="Comparecimento" value={fmtPercent(voting.participation_rate)} />
                  <Stat label="Taxa de ausência" value={fmtPercent(voting.absence_rate)} />
                  <Stat
                    label="Divergência do partido"
                    value={fmtPercent(voting.party_divergence_rate)}
                  />
                </>
              ) : (
                <p className="muted">
                  Amostra de votações ainda não disponível para este perfil.
                </p>
              )}
              <VoteHistory deputyId={deputy.id} office={office} singular={sing} />
              {deputy.frentes_count != null && (
                <p
                  className="note"
                  title={
                    "Número de frentes parlamentares que o parlamentar integra. As frentes são " +
                    "autodeclaradas e numerosas (parlamentares costumam integrar 100–200) — é um dado " +
                    "factual e apartidário, FORA do score."
                  }
                >
                  🤝 Frentes parlamentares que integra:{" "}
                  <strong>{fmtNumber(deputy.frentes_count)}</strong>{" "}
                  <span className="muted">(factual, fora do score)</span>
                </p>
              )}
            </div>

            {deputy.recess_analysis?.recess_expenses != null && (
              <div className="detail-section">
                <h3>Gastos no recesso</h3>
                <Stat
                  label={`Gasto ${office.quota} no recesso`}
                  value={fmtCurrency(deputy.recess_analysis.recess_expenses)}
                />
                <Stat
                  label="Parcela do gasto total"
                  value={fmtPercent(deputy.recess_analysis.recess_expense_share)}
                />
                {office.recessHasActivityData && (
                  <Stat
                    label="Atividade registrada no recesso"
                    value={fmtNumber(deputy.recess_analysis.recess_activity_count)}
                  />
                )}
                <p className="note muted">
                  {RECESS_SIGNAL_LABELS[deputy.recess_analysis.recess_signal ?? ""] ??
                    "Sem sinal calculado."}{" "}
                  — janelas de recesso do Congresso (Art. 57); factual, fora do score.
                </p>
              </div>
            )}

            <div className="detail-section">
              <h3>Risco Jurídico (TSE / Ficha Limpa)</h3>
              {legal.findings.length > 0 ? (
                legal.findings.map((finding) => (
                  <Stat key={finding.type} label={finding.type} value={`−${finding.points}`} />
                ))
              ) : (
                <p className="muted">
                  {legal.status === "matched"
                    ? "Sem apontamentos jurídicos na base do TSE."
                    : "Cruzamento com o TSE não configurado nesta base."}
                </p>
              )}
            </div>

            {legislative && legislative.authored_substantive != null && (
              <div className="detail-section">
                <h3>Produção legislativa (legislatura 2023–2026)</h3>
                <Stat
                  label="Proposições de autoria"
                  value={fmtNumber(legislative.authored_substantive)}
                />
                <Stat label="🏛️ Viraram norma" value={fmtNumber(legislative.became_law)} />
                <Stat label="Arquivadas" value={fmtNumber(legislative.archived)} />
                <Stat label="Em tramitação" value={fmtNumber(legislative.pending)} />
                <AuthoredPropositions
                  deputyId={deputy.id}
                  total={legislative.authored_substantive ?? 0}
                />
                {legislative.top_themes && legislative.top_themes.length > 0 && (
                  <p className="note">Temas (oficiais): {legislative.top_themes.slice(0, 4).join(" · ")}</p>
                )}
                {legislative.self_interest_count != null && legislative.self_interest_count > 0 && (
                  <p
                    className="note"
                    title={
                      "Sinal factual: proposições cujo texto trata de remuneração/privilégio do " +
                      "próprio Legislativo (subsídio, verbas, imunidade, foro, cota). Conta o TEMA — " +
                      "inclui tanto propostas que ampliam quanto as que reduzem privilégios — e NÃO " +
                      "entra no score."
                    }
                  >
                    ⚖️ Sobre remuneração/privilégio parlamentar:{" "}
                    <strong>{fmtNumber(legislative.self_interest_count)}</strong>{" "}
                    <span className="muted">(tema factual, fora do score)</span>
                  </p>
                )}
                {(() => {
                  const area = dominantArea(legislative.themes ?? []);
                  return area ? (
                    <p className="note" title={AREA_DISCLAIMER}>
                      Área predominante:{" "}
                      <span style={{ color: area.color, fontWeight: 600 }}>{area.label}</span>{" "}
                      <span className="muted">(agrupamento editorial)</span>
                    </p>
                  ) : null;
                })()}
              </div>
            )}

            {emendas && emendas.count > 0 && (
              <div className="detail-section">
                <h3>Emendas individuais{emendasYear ? ` (${emendasYear})` : ""}</h3>
                <Stat label="Quantidade" value={fmtNumber(emendas.count)} />
                <Stat label="Empenhado" value={fmtCurrency(emendas.valor_empenhado)} />
                <Stat label="Pago" value={fmtCurrency(emendas.valor_pago)} />
                {emendas.top_funcoes && emendas.top_funcoes.length > 0 && (
                  <p className="note">Áreas: {emendas.top_funcoes.slice(0, 4).join(" · ")}</p>
                )}
                <p className="note muted">
                  Fonte: Portal da Transparência. Factual, fora do score.
                </p>
              </div>
            )}

            <div className="detail-section">
              <h3>Produtividade & Custo</h3>
              <Stat label="Índice de produtividade" value={fmtNumber(performance.productivity_index)} />
              <Stat label="Discursos" value={fmtNumber(performance.speech_count)} />
              <Stat label="Proposições" value={fmtNumber(performance.authored_proposition_count)} />
              <Stat label="Salário bruto mensal" value={fmtCurrency(compensation.salary?.monthly_gross)} />
              <Stat
                label="Custo público anual estimado"
                value={fmtCurrency(
                  compensation.estimated_public_cost?.annual_max_with_office_and_housing,
                )}
              />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
