import { BAND_COLORS, BAND_LABELS, scoreBand } from "../lib/colors";
import { useCountUp } from "./AnimatedNumber";

interface Props {
  score: number;
  size?: number;
}

const R = 80;
const CX = 100;
const CY = 100;
const START = 180; // degrees, left
const END = 0; // degrees, right

function polar(angleDeg: number, radius = R) {
  const rad = (angleDeg * Math.PI) / 180;
  return { x: CX + radius * Math.cos(rad), y: CY - radius * Math.sin(rad) };
}

/** Arc path from value a to b (0–1000 mapped onto 180°→0°). */
function arc(from: number, to: number, radius = R) {
  const a1 = START - (from / 1000) * (START - END);
  const a2 = START - (to / 1000) * (START - END);
  const p1 = polar(a1, radius);
  const p2 = polar(a2, radius);
  const large = Math.abs(a2 - a1) > 180 ? 1 : 0;
  return `M ${p1.x} ${p1.y} A ${radius} ${radius} 0 ${large} 1 ${p2.x} ${p2.y}`;
}

export function Gauge({ score, size = 240 }: Props) {
  const band = scoreBand(score);
  const shown = useCountUp(score, 1100);
  const clamped = Math.min(1000, Math.max(0, shown));
  const needleAngle = START - (clamped / 1000) * (START - END);
  const needle = polar(needleAngle, R - 12);

  return (
    <div className="gauge">
      <svg viewBox="0 0 200 120" width={size} height={size * 0.6} role="img"
           aria-label={`Score de integridade ${score} de 1000`}>
        <defs>
          <linearGradient id="gauge-grad" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor={BAND_COLORS.low} />
            <stop offset="45%" stopColor={BAND_COLORS.medium} />
            <stop offset="78%" stopColor={BAND_COLORS.high} />
            <stop offset="100%" stopColor={BAND_COLORS.high} />
          </linearGradient>
        </defs>
        {/* faint full track + colored gradient arc */}
        <path d={arc(0, 1000)} stroke="var(--border)" strokeWidth="16" fill="none"
              strokeLinecap="round" />
        <path d={arc(0, 1000)} stroke="url(#gauge-grad)" strokeWidth="16" fill="none"
              strokeLinecap="round" opacity="0.92" />
        {/* needle */}
        <line className="gauge-needle" x1={CX} y1={CY} x2={needle.x} y2={needle.y}
              stroke={BAND_COLORS[band]} strokeWidth="4" strokeLinecap="round" />
        <circle cx={CX} cy={CY} r="7" fill={BAND_COLORS[band]} />
        <circle cx={CX} cy={CY} r="13" fill="none" stroke={BAND_COLORS[band]} strokeWidth="2"
                opacity="0.4" />
      </svg>
      <div className="reading">
        <div className="num" style={{ color: BAND_COLORS[band] }}>{Math.round(shown)}</div>
        <div className="label" style={{ color: BAND_COLORS[band] }}>{BAND_LABELS[band]}</div>
      </div>
    </div>
  );
}
