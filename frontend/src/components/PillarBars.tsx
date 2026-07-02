import type { Score } from "../types";

interface Pillar {
  key: string;
  label: string;
  penalty: number;
  max: number;
  color: string;
}

export function pillarsOf(score: Score): Pillar[] {
  return [
    { key: "cost", label: "Custo ao contribuinte", penalty: score.cost_penalty, max: score.max_cost_penalty, color: "#f59e0b" },
    { key: "productivity", label: "Baixa produção", penalty: score.productivity_penalty, max: score.max_productivity_penalty, color: "#a78bfa" },
    { key: "inefficiency", label: "Faltas (plenário)", penalty: score.inefficiency_penalty, max: score.max_inefficiency_penalty, color: "#8b5cf6" },
    { key: "incoherence", label: "Incoerência partidária", penalty: score.incoherence_penalty, max: score.max_incoherence_penalty, color: "#22d3ee" },
    { key: "legal", label: "Risco jurídico", penalty: score.legal_penalty, max: score.max_legal_penalty, color: "#ef4444" },
    { key: "sanction", label: "Fornecedor sancionado", penalty: score.sanction_penalty, max: score.max_sanction_penalty, color: "#fb7185" },
  ];
}

export function PillarBars({ score, compact = false }: { score: Score; compact?: boolean }) {
  return (
    <div className="minibars">
      {pillarsOf(score).map((pillar) => {
        const pct = pillar.max ? Math.min(100, (pillar.penalty / pillar.max) * 100) : 0;
        return (
          <div className="minibar" key={pillar.key}>
            <span>{pillar.label}</span>
            <div className="track">
              <div
                className="fill"
                style={{ width: `${pct}%`, background: pillar.color }}
              />
            </div>
            <span className="val">
              −{pillar.penalty}
              {!compact && <span className="muted" style={{ fontWeight: 400 }}>/{pillar.max}</span>}
            </span>
          </div>
        );
      })}
    </div>
  );
}
