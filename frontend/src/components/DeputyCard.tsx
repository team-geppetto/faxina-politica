import type { Deputy } from "../types";
import { scoreColor } from "../lib/colors";
import { fmtCurrency, fmtNumber } from "../lib/format";
import { Avatar } from "./Avatar";
import { PillarBars } from "./PillarBars";

interface Props {
  deputy: Deputy;
  onSelect: (deputy: Deputy) => void;
}

export function DeputyCard({ deputy, onSelect }: Props) {
  const color = scoreColor(deputy.score.integrity);
  return (
    <button className="card" onClick={() => onSelect(deputy)}>
      <div className="card-head">
        <Avatar id={deputy.id} src={deputy.photo_url} name={deputy.name} />
        <div className="who">
          <strong>{deputy.name}</strong>
          <span className="tag">
            {deputy.party} · {deputy.state}
          </span>
        </div>
        <span className="score-pill" style={{ color, background: `${color}1f` }}>
          {deputy.score.integrity}
        </span>
      </div>

      <PillarBars score={deputy.score} compact />

      <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.8rem" }}>
        <span className="muted">Gasto CEAP</span>
        <strong>{fmtCurrency(deputy.fiscal.total_net_expenses)}</strong>
      </div>
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.8rem" }}>
        <span className="muted">Produtividade</span>
        <strong>{fmtNumber(deputy.performance.productivity_index)}</strong>
      </div>
    </button>
  );
}
