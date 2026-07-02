import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import type { Database, Deputy } from "../types";
import type { InsightsData } from "./InsightsModal";
import type { Tab } from "../lib/url";
import { Avatar } from "./Avatar";
import { AnimatedNumber } from "./AnimatedNumber";
import { fmtCompactCurrency, fmtCurrency, fmtNumber } from "../lib/format";
import { useOffice } from "../lib/office";

function publicCost(deputy: Deputy): number {
  return Number(deputy.compensation?.estimated_public_cost?.annual_max_with_office_and_housing ?? 0);
}

function median(values: number[]): number {
  if (values.length === 0) return 0;
  const sorted = [...values].sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
}

interface Step {
  text: ReactNode;
  stage: ReactNode;
}

interface Props {
  db: Database;
  insights: InsightsData | null;
  onOpenDeputy: (deputy: Deputy) => void;
  onGoTab: (tab: Tab) => void;
}

export function Storytelling({ db, insights, onOpenDeputy, onGoTab }: Props) {
  const office = useOffice();
  const sing = office.singular.toLowerCase();
  const plur = office.plural.toLowerCase();
  const facts = useMemo(() => {
    const deputies = db.deputies;
    const costs = deputies.map(publicCost);
    const totalCost = costs.reduce((sum, value) => sum + value, 0);
    const topSpender = deputies.reduce((a, b) => (publicCost(b) > publicCost(a) ? b : a));
    const minWageMonthly = insights?.minimum_wage_monthly ?? null;
    const annualMinWage = minWageMonthly ? minWageMonthly * 13 : null; // inclui 13º
    const topInMinWages = annualMinWage ? publicCost(topSpender) / annualMinWage : null;
    const integrities = deputies.map((d) => d.score.integrity);
    const medianIntegrity = Math.round(median(integrities));
    const nearPerfect = deputies.filter((d) => d.score.integrity >= 950).length;
    const sanctioned = deputies.filter((d) => d.score.sanction_penalty > 0);
    const becameLaw = deputies.reduce((sum, d) => sum + (d.legislative?.became_law ?? 0), 0);
    return {
      count: deputies.length,
      totalCost,
      topSpender,
      topInMinWages,
      medianIntegrity,
      nearPerfect,
      sanctioned,
      becameLaw,
      year: db.year,
    };
  }, [db, insights]);

  const steps: Step[] = useMemo(() => {
    const top = facts.topSpender;
    return [
      {
        text: (
          <>
            <h2>Quanto custa um {sing}?</h2>
            <p>
              Cada um dos <strong>{fmtNumber(facts.count)}</strong> {plur} custa ao contribuinte
              salário, verba de gabinete, auxílio-moradia, cota parlamentar e mais. Role para ver os
              números — todos de fontes públicas, sem opinião.
            </p>
            <p className="muted">Dados do ano-base {facts.year} (parcial/estimado).</p>
          </>
        ),
        stage: (
          <div className="story-big">
            <span className="story-kicker">custo público estimado / ano</span>
            <span className="story-num">
              <AnimatedNumber
                value={facts.totalCost / facts.count}
                format={(n) => fmtCompactCurrency(n)}
              />
            </span>
            <span className="muted">média por {sing}</span>
          </div>
        ),
      },
      {
        text: (
          <>
            <h2>O maior custo</h2>
            <p>
              No topo está <strong>{top.name}</strong> ({top.party} · {top.state}), com o maior custo
              público anual estimado da Casa. Clique para ver o perfil completo.
            </p>
          </>
        ),
        stage: (
          <button className="story-deputy" type="button" onClick={() => onOpenDeputy(top)}>
            <Avatar id={top.id} src={top.photo_url} name={top.name} className="story-avatar" />
            <span className="story-num">
              <AnimatedNumber value={publicCost(top)} format={(n) => fmtCompactCurrency(n)} />
            </span>
            <strong>{top.name}</strong>
            <span className="muted">
              {top.party} · {top.state}
            </span>
          </button>
        ),
      },
      {
        text: (
          <>
            <h2>Tudo somado</h2>
            <p>
              Juntos, os {fmtNumber(facts.count)} deputados custam cerca de{" "}
              <strong>{fmtCurrency(facts.totalCost)}</strong> por ano (estimado).
            </p>
            {facts.topInMinWages != null && (
              <p>
                Só o maior custo equivale a <strong>{fmtNumber(Math.round(facts.topInMinWages))}</strong>{" "}
                salários mínimos anuais.
              </p>
            )}
          </>
        ),
        stage: (
          <div className="story-big">
            <span className="story-kicker">os {fmtNumber(facts.count)} juntos · por ano</span>
            <span className="story-num">
              <AnimatedNumber value={facts.totalCost} format={(n) => fmtCompactCurrency(n)} />
            </span>
            <span className="muted">custo público estimado</span>
          </div>
        ),
      },
      {
        text: (
          <>
            <h2>Quase ninguém tira nota máxima</h2>
            <p>
              O Score de Integridade vai de 0 a 1000 e parte de 1000, descontando por gasto acima da
              média, faltas, incoerência e risco. A mediana fica em{" "}
              <strong>{fmtNumber(facts.medianIntegrity)}</strong> — e apenas{" "}
              <strong>{fmtNumber(facts.nearPerfect)}</strong> passam de 950.
            </p>
            <p className="muted">A metodologia completa está na aba Metodologia.</p>
          </>
        ),
        stage: (
          <div className="story-big">
            <span className="story-kicker">mediana do score</span>
            <span className="story-num">
              <AnimatedNumber value={facts.medianIntegrity} format={(n) => fmtNumber(Math.round(n))} />
            </span>
            <span className="muted">de 1000</span>
          </div>
        ),
      },
      {
        text: (
          <>
            <h2>Fornecedores com problema</h2>
            <p>
              Cruzando as despesas com o cadastro de empresas sancionadas (CEIS) do Portal da
              Transparência, <strong>{fmtNumber(facts.sanctioned.length)}</strong> {plur} pagaram a
              fornecedores impedidos ou inidôneos.
            </p>
          </>
        ),
        stage: (
          <div className="story-big">
            <span className="story-kicker">{plur} com fornecedor sancionado</span>
            <span className="story-num danger">
              <AnimatedNumber value={facts.sanctioned.length} format={(n) => fmtNumber(Math.round(n))} />
            </span>
            <span className="muted">{facts.sanctioned.length} de {fmtNumber(facts.count)}</span>
          </div>
        ),
      },
      {
        text: (
          <>
            <h2>Agora explore por conta própria</h2>
            <p>
              Estes são só alguns recortes. Os {fmtNumber(facts.count)} deputados também produziram
              proposições que viraram lei (<strong>{fmtNumber(facts.becameLaw)}</strong> no total).
              Mergulhe nos dados:
            </p>
            <div className="story-cta">
              <button type="button" onClick={() => onGoTab("panel")}>
                🗺️ Painel
              </button>
              <button type="button" onClick={() => onGoTab("rankings")}>
                🏆 Rankings
              </button>
              <button type="button" onClick={() => onGoTab("method")}>
                📋 Metodologia
              </button>
            </div>
          </>
        ),
        stage: (
          <div className="story-big">
            <span className="story-kicker">proposições que viraram lei</span>
            <span className="story-num good">
              <AnimatedNumber value={facts.becameLaw} format={(n) => fmtNumber(Math.round(n))} />
            </span>
            <span className="muted">legislatura 2023–2026</span>
          </div>
        ),
      },
    ];
  }, [facts, onOpenDeputy, onGoTab]);

  const [active, setActive] = useState(0);
  const stepRefs = useRef<(HTMLDivElement | null)[]>([]);

  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            setActive(Number((entry.target as HTMLElement).dataset.idx));
          }
        }
      },
      // O passo "ativo" é o que cruza o centro vertical da viewport.
      { rootMargin: "-45% 0px -45% 0px", threshold: 0 },
    );
    for (const element of stepRefs.current) {
      if (element) observer.observe(element);
    }
    return () => observer.disconnect();
  }, [steps.length]);

  return (
    <div className="story">
      <p className="panel-sub">
        Uma leitura guiada pelos números — role para baixo. Prefere explorar livre? Use as outras
        abas.
      </p>
      <div className="story-layout">
        <div className="story-stage" aria-hidden="true">
          <div className="story-stage-card panel" key={active}>
            {steps[active]?.stage}
          </div>
        </div>
        <div className="story-steps">
          {steps.map((step, index) => (
            <div
              key={index}
              data-idx={index}
              ref={(element) => {
                stepRefs.current[index] = element;
              }}
              className={index === active ? "story-step is-active" : "story-step"}
            >
              <div className="story-step-body">{step.text}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
