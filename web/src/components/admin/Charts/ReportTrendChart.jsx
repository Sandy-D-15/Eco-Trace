import React from 'react';
import { colors } from '../../../theme/colors';
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';

export default function ReportTrendChart({ data }) {
  if (!data?.length) {
    return <div className="flex h-64 items-center justify-center text-xs text-slate-500">No report data for this period.</div>;
  }
  return (
    <div className="h-64 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 8, right: 12, bottom: 4, left: -18 }}>
          <CartesianGrid stroke="currentColor" className="text-neutral-200 dark:text-neutral-800" strokeDasharray="3 3" vertical={false} />
          <XAxis dataKey="period" tick={{ fontSize: 10 }} className="fill-neutral-500 dark:fill-neutral-400" tickLine={false} axisLine={false} />
          <YAxis allowDecimals={false} tick={{ fontSize: 10 }} className="fill-neutral-500 dark:fill-neutral-400" tickLine={false} axisLine={false} />
          <Tooltip contentStyle={{ borderRadius: 8, fontSize: 12 }} />
          <Line type="monotone" dataKey="count" name="Reports" stroke={colors.primary} strokeWidth={2.5} dot={{ r: 3, fill: colors.primary }} activeDot={{ r: 5 }} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
