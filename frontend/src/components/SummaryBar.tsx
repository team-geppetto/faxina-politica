import type { Deputy } from "../types";
import { fmtCurrency, fmtNumber } from "../lib/format";
import { scoreBand } from "../lib/colors";
import { useOffice } from "../lib/office";
import { AnimatedNumber } from "./AnimatedNumber";

const asInt = (n: number) => fmtNumber(Math.round(n));

export function SummaryBar({ deputies }: { deputies: Deputy[] }) {
  const office = useOffice();
  const n = deputies.length || 1;
  const avg = Math.round(deputies.reduce((acc, d) => acc + d.score.integrity, 0) / n);
  const critical = deputies.filter((d) => scoreBand(d.score.integrity) === "low").length;
  const sanctioned = deputies.filter((d) => d.fiscal.sanctioned_supplier_count > 0).length;
  const totalSpend = deputies.reduce((acc, d) => acc + (d.fiscal.total_net_expenses ?? 0), 0);

  const kpis: { label: string; value: number; format: (n: number) => string }[] = [
    { label: office.plural, value: deputies.length, format: asInt },
    { label: "Score médio", value: avg, format: asInt },
    { label: "Em risco crítico", value: critical, format: asInt },
    { label: "Com fornecedor sancionado", value: sanctioned, format: asInt },
    { label: `Gasto ${office.quota} somado`, value: totalSpend, format: (v) => fmtCurrency(v) },
  ];

  return (
    <section className="summary" aria-label="Resumo">
      {kpis.map(({ label, value, format }) => (
        <article className="kpi" key={label}>
          <span>{label}</span>
          <strong>
            <AnimatedNumber value={value} format={format} />
          </strong>
        </article>
      ))}
    </section>
  );
}
