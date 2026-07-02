import {
  CartesianGrid,
  ReferenceArea,
  ReferenceLine,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from "recharts";
import type { Deputy } from "../../types";
import { BAND_COLORS } from "../../lib/colors";
import { chartColors, useTheme } from "../../lib/theme";
import {
  SPECTRUM_COLORS,
  SPECTRUM_LABELS,
  SPECTRUM_ORDER,
  type Spectrum,
  spectrumOf,
} from "../../lib/spectrum";
import { fmtCurrency } from "../../lib/format";

interface Bubble {
  x: number;
  y: number;
  z: number;
  name: string;
  party: string;
  state: string;
  spectrum: Spectrum;
  cost: number;
}

/**
 * Bubble chart: each bubble is a deputy. x = gasto CEAP vs. média da Câmara,
 * y = integridade, tamanho = custo público anual estimado, cor = orientação.
 */
export function BubbleChart({ deputies }: { deputies: Deputy[] }) {
  const { resolved } = useTheme();
  const c = chartColors(resolved);
  const axis = { fill: c.axis, fontSize: 12 };

  const bySpectrum = new Map<Spectrum, Bubble[]>();
  for (const deputy of deputies) {
    const ratio = deputy.fiscal.overall_average_ratio;
    if (ratio == null) continue;
    const spectrum = spectrumOf(deputy.party);
    const cost =
      deputy.compensation.estimated_public_cost?.annual_max_with_office_and_housing ??
      deputy.fiscal.total_net_expenses ??
      0;
    const bubble: Bubble = {
      x: Number(ratio.toFixed(2)),
      y: deputy.score.integrity,
      z: Math.max(1, cost),
      name: deputy.name,
      party: deputy.party,
      state: deputy.state,
      spectrum,
      cost,
    };
    const list = bySpectrum.get(spectrum) ?? [];
    list.push(bubble);
    bySpectrum.set(spectrum, list);
  }

  const present = SPECTRUM_ORDER.filter((s) => bySpectrum.has(s));

  return (
    <>
      <ResponsiveContainer width="100%" height={460}>
        <ScatterChart margin={{ top: 12, right: 20, bottom: 34, left: 0 }}>
          <defs>
            {present.map((spectrum) => (
              <radialGradient key={spectrum} id={`bubble-${spectrum}`} cx="35%" cy="35%" r="65%">
                <stop offset="0%" stopColor={SPECTRUM_COLORS[spectrum]} stopOpacity={0.95} />
                <stop offset="100%" stopColor={SPECTRUM_COLORS[spectrum]} stopOpacity={0.55} />
              </radialGradient>
            ))}
          </defs>

          {/* Faixas semânticas de integridade (fundo). */}
          <ReferenceArea y1={800} y2={1000} fill={BAND_COLORS.high} fillOpacity={0.07} />
          <ReferenceArea y1={500} y2={800} fill={BAND_COLORS.medium} fillOpacity={0.06} />
          <ReferenceArea y1={0} y2={500} fill={BAND_COLORS.low} fillOpacity={0.06} />

          <CartesianGrid stroke={c.grid} />
          <XAxis
            type="number"
            dataKey="x"
            name="Gasto vs. média"
            tick={axis}
            domain={[0, "dataMax"]}
            tickFormatter={(v) => `${v}×`}
            label={{
              value: "Gasto CEAP vs. média da Câmara  (1× = média)",
              position: "bottom",
              fill: c.axis,
              fontSize: 12,
            }}
          />
          <YAxis
            type="number"
            dataKey="y"
            name="Integridade"
            domain={[0, 1000]}
            ticks={[0, 250, 500, 800, 1000]}
            tick={axis}
            label={{ value: "Integridade", angle: -90, position: "insideLeft", fill: c.axis, fontSize: 12 }}
          />
          <ZAxis type="number" dataKey="z" range={[60, 620]} name="Custo público" />
          <ReferenceLine x={1} stroke={c.axis} strokeDasharray="5 5" />

          <Tooltip
            cursor={{ strokeDasharray: "3 3", stroke: c.axis }}
            content={({ active, payload }) => {
              if (!active || !payload?.length) return null;
              const b = payload[0].payload as Bubble;
              return (
                <div
                  style={{
                    padding: "10px 12px",
                    background: c.tooltipBg,
                    border: `1px solid ${c.tooltipBorder}`,
                    borderRadius: 10,
                    color: c.text,
                    minWidth: 180,
                  }}
                >
                  <strong>{b.name}</strong>
                  <div style={{ color: c.muted, fontSize: 12, marginBottom: 6 }}>
                    {b.party} · {b.state} ·{" "}
                    <span style={{ color: SPECTRUM_COLORS[b.spectrum] }}>
                      {SPECTRUM_LABELS[b.spectrum]}
                    </span>
                  </div>
                  <div style={{ fontSize: 12 }}>Integridade: <b>{b.y}</b></div>
                  <div style={{ fontSize: 12 }}>Gasto: <b>{b.x}×</b> a média</div>
                  <div style={{ fontSize: 12 }}>Custo público/ano: <b>{fmtCurrency(b.cost)}</b></div>
                </div>
              );
            }}
          />

          {present.map((spectrum) => (
            <Scatter
              key={spectrum}
              name={SPECTRUM_LABELS[spectrum]}
              data={bySpectrum.get(spectrum)}
              fill={`url(#bubble-${spectrum})`}
              stroke={SPECTRUM_COLORS[spectrum]}
              strokeOpacity={0.5}
            />
          ))}
        </ScatterChart>
      </ResponsiveContainer>

      <div className="legend-parties">
        {present.map((spectrum) => (
          <span key={spectrum}>
            <i style={{ background: SPECTRUM_COLORS[spectrum] }} />
            {SPECTRUM_LABELS[spectrum]} ({bySpectrum.get(spectrum)?.length ?? 0})
          </span>
        ))}
        <span style={{ color: "var(--faint)" }}>· tamanho da bolha = custo público/ano</span>
      </div>
    </>
  );
}
