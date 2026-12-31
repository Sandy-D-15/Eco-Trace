import React from 'react';
import { colors as themeColors } from '../../../theme/colors';
import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from 'recharts';

const colors = [themeColors.primary, themeColors.primaryDark, themeColors.info, themeColors.purple, themeColors.primaryLight, themeColors.warning, themeColors.danger, themeColors.neutral500, themeColors.success];

export default function CategoryChart({ data }) {
  const nonZero = (data || []).filter((item) => item.count > 0);
  if (!nonZero.length) {
    return <div className="flex h-64 items-center justify-center text-xs text-slate-500">No category data yet.</div>;
  }
  return (
    <div className="grid min-h-64 grid-cols-1 items-center gap-2 sm:grid-cols-[1fr_0.85fr]">
      <div className="h-64 min-w-0">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie data={nonZero} dataKey="count" nameKey="category" innerRadius={58} outerRadius={92} paddingAngle={2}>
              {nonZero.map((item, index) => <Cell key={item.category} fill={colors[index % colors.length]} />)}
            </Pie>
            <Tooltip formatter={(value, name) => [value, name]} contentStyle={{ borderRadius: 8, fontSize: 12 }} />
          </PieChart>
        </ResponsiveContainer>
      </div>
      <ul className="grid grid-cols-2 gap-x-3 gap-y-2 text-[10px] sm:grid-cols-1">
        {nonZero.map((item, index) => (
          <li key={item.category} className="flex min-w-0 items-center gap-2 text-slate-600">
            <span className="h-2 w-2 shrink-0 rounded-full" style={{ backgroundColor: colors[index % colors.length] }} />
            <span className="flex-1 truncate">{item.category}</span>
            <span className="font-semibold tabular-nums text-slate-800">{item.count}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
