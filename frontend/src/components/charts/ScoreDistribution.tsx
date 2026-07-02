import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  LabelList,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { Deputy } from "../../types";
import { BAND_COLORS } from "../../lib/colors";
import { scoreHistogram } from "../../lib/data";
import { useOffice } from "../../lib/office";
import { chartColors, useTheme } from "../../lib/theme";

export function ScoreDistribution({ deputies }: { deputies: Deputy[] }) {
  const { resolved } = useTheme();
  const office = useOffice();
  const c = chartColors(resolved);
  const axis = { fill: c.axis, fontSize: 12 };
  const bins = scoreHistogram(deputies).map((bin) => ({
    label: bin.label,
    total: bin.high + bin.medium + bin.low,
    color: bin.start >= 800 ? BAND_COLORS.high : bin.start >= 500 ? BAND_COLORS.medium : BAND_COLORS.low,
  }));

  return (
    <ResponsiveContainer width="100%" height={280}>
      <BarChart data={bins} margin={{ top: 8, right: 8, bottom: 4, left: -18 }}>
        <CartesianGrid strokeDasharray="3 3" stroke={c.grid} vertical={false} />
        <XAxis dataKey="label" tick={axis} interval={0} angle={-30} textAnchor="end" height={50} />
        <YAxis tick={axis} allowDecimals={false} />
        <Tooltip
          cursor={{ fill: c.cursor }}
          formatter={(value) => [`${value} ${office.plural.toLowerCase()}`, "Faixa"]}
          contentStyle={{ background: c.tooltipBg, border: `1px solid ${c.tooltipBorder}` }}
          labelStyle={{ color: c.text }}
          itemStyle={{ color: c.text }}
        />
        <Bar dataKey="total" radius={[6, 6, 0, 0]}>
          {bins.map((bin) => (
            <Cell key={bin.label} fill={bin.color} />
          ))}
          <LabelList dataKey="total" position="top" fill={c.text} fontSize={11} />
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
