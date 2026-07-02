import { useEffect, useRef, useState } from "react";

export interface InsightCard {
  id: string;
  kind: "stat" | "comparison" | "quote" | "reflection";
  title: string;
  body: string;
  label?: string;
  metric?: string | null;
  source?: string | null;
  emphasis?: string;
  enabled?: boolean;
  weight?: number;
}

export interface InsightsData {
  version: number;
  minimum_wage_monthly?: number;
  cards: InsightCard[];
}

export const INSIGHTS_HIDDEN_KEY = "poligrafo-insights-hidden";
const AUTO_ADVANCE_MS = 6000;

const KIND_ICON: Record<InsightCard["kind"], string> = {
  stat: "📊",
  comparison: "⚖️",
  quote: "❝",
  reflection: "💡",
};

/** Carrega os cards de insights (arquivo editável servido como os demais dados). */
export async function loadInsights(
  file = "data/insights.json",
): Promise<InsightsData | null> {
  try {
    const response = await fetch(file, { cache: "no-cache" });
    if (!response.ok) return null;
    const data = (await response.json()) as InsightsData;
    return data?.cards?.length ? data : null;
  } catch {
    return null;
  }
}

export function InsightsModal({ data, onClose }: { data: InsightsData; onClose: () => void }) {
  // Seleção ALEATÓRIA de cards a cada abertura (mix de fatos e reflexões).
  const [cards] = useState(() => {
    const pool = data.cards.filter((c) => c.enabled !== false);
    for (let i = pool.length - 1; i > 0; i -= 1) {
      const j = Math.floor(Math.random() * (i + 1));
      [pool[i], pool[j]] = [pool[j], pool[i]];
    }
    return pool.slice(0, 10);
  });
  const [index, setIndex] = useState(0);
  const [dontShow, setDontShow] = useState(false);
  const dialogRef = useRef<HTMLDivElement>(null);

  const [paused, setPaused] = useState(false);
  const total = cards.length;
  const go = (delta: number) => setIndex((i) => (i + delta + total) % total);
  const reducedMotion =
    typeof window !== "undefined" &&
    Boolean(window.matchMedia?.("(prefers-reduced-motion: reduce)").matches);

  const close = () => {
    try {
      if (dontShow) localStorage.setItem(INSIGHTS_HIDDEN_KEY, "1");
    } catch {
      /* ignore */
    }
    onClose();
  };

  useEffect(() => {
    dialogRef.current?.focus();
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") close();
      else if (e.key === "ArrowRight") go(1);
      else if (e.key === "ArrowLeft") go(-1);
    };
    window.addEventListener("keydown", onKey);
    document.body.style.overflow = "hidden";
    return () => {
      window.removeEventListener("keydown", onKey);
      document.body.style.overflow = "";
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dontShow, total]);

  // Auto-avanço: passa para o próximo card sozinho; pausa no hover e em reduced-motion.
  useEffect(() => {
    if (reducedMotion || paused || total < 2) return;
    const id = window.setTimeout(() => setIndex((i) => (i + 1) % total), AUTO_ADVANCE_MS);
    return () => window.clearTimeout(id);
  }, [index, paused, total, reducedMotion]);

  if (!total) return null;
  const card = cards[Math.min(index, total - 1)];

  return (
    <div className="overlay insights-overlay" onClick={close}>
      <div
        className="insights-modal"
        ref={dialogRef}
        tabIndex={-1}
        role="dialog"
        aria-modal="true"
        aria-label="Destaques"
        onClick={(e) => e.stopPropagation()}
        onMouseEnter={() => setPaused(true)}
        onMouseLeave={() => setPaused(false)}
      >
        {!reducedMotion && total > 1 && (
          <div className="insights-progress" aria-hidden>
            <div
              key={index}
              className={paused ? "insights-progress-fill paused" : "insights-progress-fill"}
              style={{ animationDuration: `${AUTO_ADVANCE_MS}ms` }}
            />
          </div>
        )}
        <button className="close" onClick={close} aria-label="Fechar">
          ✕
        </button>

        <div
          className={`insight-card emphasis-${card.emphasis ?? "normal"} kind-${card.kind}`}
          key={card.id}
        >
          <div className="insight-top">
            <span className="insight-chip">
              <span aria-hidden>{KIND_ICON[card.kind] ?? "💡"}</span>
              {card.label ?? card.kind}
            </span>
            <span className="insight-count">
              {index + 1} / {total}
            </span>
          </div>
          {card.metric ? (
            <>
              <div className="insight-metric">{card.metric}</div>
              <h2 className="insight-title">{card.title}</h2>
            </>
          ) : (
            <h2 className="insight-title insight-title-hero">{card.title}</h2>
          )}
          <p className="insight-body">{card.body}</p>
          {card.source && <p className="insight-source">Fonte: {card.source}</p>}
        </div>

        <div className="insights-nav">
          <button onClick={() => go(-1)} aria-label="Anterior" disabled={total < 2}>
            ‹
          </button>
          <div className="insights-dots" role="tablist">
            {cards.map((c, i) => (
              <button
                key={c.id}
                className={i === index ? "dot active" : "dot"}
                aria-label={`Card ${i + 1}`}
                aria-selected={i === index}
                onClick={() => setIndex(i)}
              />
            ))}
          </div>
          <button onClick={() => go(1)} aria-label="Próximo" disabled={total < 2}>
            ›
          </button>
        </div>

        <label className="insights-dismiss">
          <input
            type="checkbox"
            checked={dontShow}
            onChange={(e) => setDontShow(e.target.checked)}
          />
          Não mostrar novamente
        </label>
      </div>
    </div>
  );
}
