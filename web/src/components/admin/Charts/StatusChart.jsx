import React from 'react';
import { colors } from '../../../theme/colors';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';

export default function StatusChart({ data }) {
  const rows = (data || []).filter((item) => item.count > 0);
  if (!rows.length) {
    return <div className="flex h-64 items-center justify-center text-xs text-slate-500">No status data yet.</div>;
  }
  return (
    <div className="h-64 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={rows} margin={{ top: 8, right: 8, bottom: 30, left: -18 }}>
          <CartesianGrid stroke="currentColor" className="text-neutral-200 dark:text-neutral-800" strokeDasharray="3 3" vertical={false} />
          <XAxis dataKey="status" interval={0} angle={-22} textAnchor="end" tick={{ fontSize: 9 }} className="fill-neutral-500 dark:fill-neutral-400" tickLine={false} axisLine={false} />
          <YAxis allowDecimals={false} tick={{ fontSize: 10 }} className="fill-neutral-500 dark:fill-neutral-400" tickLine={false} axisLine={false} />
          <Tooltip contentStyle={{ borderRadius: 8, fontSize: 12 }} />
          <Bar dataKey="count" name="Reports" fill={colors.primary} radius={[4, 4, 0, 0]} maxBarSize={38} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
