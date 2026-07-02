import {
  Bar,
  BarChart,
  Cell,
  LabelList,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { Deputy } from "../../types";
import { chartColors, useTheme } from "../../lib/theme";
import {
  SPECTRUM_COLORS,
  SPECTRUM_LABELS,
  SPECTRUM_ORDER,
  type Spectrum,
  spectrumOf,
} from "../../lib/spectrum";

/** Average integrity by ideological spectrum (editorial classification). */
export function SpectrumChart({ deputies }: { deputies: Deputy[] }) {
  const { resolved } = useTheme();
  const c = chartColors(resolved);
  const axis = { fill: c.axis, fontSize: 12 };

  const buckets = new Map<Spectrum, number[]>();
  for (const deputy of deputies) {
    const s = spectrumOf(deputy.party);
    const list = buckets.get(s) ?? [];
    list.push(deputy.score.integrity);
    buckets.set(s, list);
  }

  const data = SPECTRUM_ORDER.filter((s) => buckets.has(s)).map((s) => {
    const scores = buckets.get(s)!;
    return {
      spectrum: s,
      label: SPECTRUM_LABELS[s],
      avg: Math.round(scores.reduce((a, b) => a + b, 0) / scores.length),
      count: scores.length,
    };
  });

  return (
    <ResponsiveContainer width="100%" height={260}>
      <BarChart data={data} margin={{ top: 16, right: 12, bottom: 4, left: -10 }}>
        <XAxis dataKey="label" tick={axis} />
        <YAxis domain={[0, 1000]} tick={axis} />
        <Tooltip
          cursor={{ fill: c.cursor }}
          formatter={(value: number, _n, item) => [
            `Score médio ${value} · ${(item?.payload as { count: number })?.count} deputados`,
            "",
          ]}
          contentStyle={{ background: c.tooltipBg, border: `1px solid ${c.tooltipBorder}` }}
          labelStyle={{ color: c.text }}
          itemStyle={{ color: c.text }}
        />
        <Bar dataKey="avg" radius={[8, 8, 0, 0]} barSize={64}>
          {data.map((d) => (
            <Cell key={d.spectrum} fill={SPECTRUM_COLORS[d.spectrum]} />
          ))}
          <LabelList dataKey="avg" position="top" fill={c.text} fontSize={13} />
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
