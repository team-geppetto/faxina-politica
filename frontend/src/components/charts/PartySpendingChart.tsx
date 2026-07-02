import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { Deputy } from "../../types";
import { partyColor } from "../../lib/colors";
import { partyStats } from "../../lib/data";
import { fmtCurrency, truncateLabel } from "../../lib/format";
import { useOffice } from "../../lib/office";
import { chartColors, useTheme } from "../../lib/theme";

/** Average quota spending per officeholder, by party (parties with >= minSize members). */
export function PartySpendingChart({ deputies, minSize = 5 }: { deputies: Deputy[]; minSize?: number }) {
  const { resolved } = useTheme();
  const office = useOffice();
  const c = chartColors(resolved);
  const axis = { fill: c.axis, fontSize: 12 };
  const stats = partyStats(deputies)
    .filter((stat) => stat.count >= minSize)
    .sort((a, b) => b.avgCeap - a.avgCeap)
    .map((stat) => ({ party: stat.party, avgCeap: Math.round(stat.avgCeap), count: stat.count }));

  return (
    <ResponsiveContainer width="100%" height={Math.max(260, stats.length * 26)}>
      <BarChart data={stats} layout="vertical" margin={{ top: 4, right: 16, bottom: 4, left: 8 }}>
        <CartesianGrid strokeDasharray="3 3" stroke={c.grid} horizontal={false} />
        <XAxis type="number" tick={axis} tickFormatter={(value) => `${Math.round(value / 1000)}k`} />
        <YAxis
          type="category"
          dataKey="party"
          tick={axis}
          width={70}
          tickFormatter={(value: string) => truncateLabel(value)}
        />
        <Tooltip
          cursor={{ fill: c.cursor }}
          formatter={(value: number) => [
            fmtCurrency(value),
            `Média ${office.quota}/${office.singular.toLowerCase()}`,
          ]}
          contentStyle={{ background: c.tooltipBg, border: `1px solid ${c.tooltipBorder}` }}
          labelStyle={{ color: c.text }}
          itemStyle={{ color: c.text }}
        />
        <Bar dataKey="avgCeap" radius={[0, 6, 6, 0]} barSize={16}>
          {stats.map((stat) => (
            <Cell key={stat.party} fill={partyColor(stat.party)} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
