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
import { scoreColor } from "../../lib/colors";
import { partyStats } from "../../lib/data";
import { truncateLabel } from "../../lib/format";
import { chartColors, useTheme } from "../../lib/theme";

/** Average integrity by party, for parties with a meaningful bench (>= minSize). */
export function PartyScoreChart({ deputies, minSize = 5 }: { deputies: Deputy[]; minSize?: number }) {
  const { resolved } = useTheme();
  const c = chartColors(resolved);
  const axis = { fill: c.axis, fontSize: 12 };
  const stats = partyStats(deputies)
    .filter((stat) => stat.count >= minSize)
    .sort((a, b) => b.avgIntegrity - a.avgIntegrity);

  const height = Math.max(260, stats.length * 26);

  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart
        data={stats}
        layout="vertical"
        margin={{ top: 4, right: 44, bottom: 4, left: 8 }}
      >
        <XAxis type="number" domain={[0, 1000]} tick={axis} hide />
        <YAxis
          type="category"
          dataKey="party"
          tick={axis}
          width={70}
          tickFormatter={(value: string) => truncateLabel(value)}
        />
        <Tooltip
          cursor={{ fill: c.cursor }}
          formatter={(value: number, _name, item) => [
            `Score médio ${value} · ${(item?.payload as { count: number })?.count} deputados`,
            "",
          ]}
          contentStyle={{ background: c.tooltipBg, border: `1px solid ${c.tooltipBorder}` }}
          labelStyle={{ color: c.text }}
          itemStyle={{ color: c.text }}
        />
        <Bar dataKey="avgIntegrity" radius={[0, 6, 6, 0]} barSize={16}>
          {stats.map((stat) => (
            <Cell key={stat.party} fill={scoreColor(stat.avgIntegrity)} />
          ))}
          <LabelList dataKey="avgIntegrity" position="right" fill={c.text} fontSize={12} />
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
