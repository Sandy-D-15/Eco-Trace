import React from 'react';

export default function StatCard({ label, value, icon: Icon, tone = 'emerald', hint }) {
  const tones = {
    emerald: 'bg-emerald-50 text-emerald-800',
    amber: 'bg-amber-50 text-amber-800',
    blue: 'bg-blue-50 text-blue-800',
    slate: 'bg-slate-100 text-slate-700',
    rose: 'bg-rose-50 text-rose-800',
    violet: 'bg-violet-50 text-violet-800',
  };
  return (
    <article className="min-w-0 rounded-xl border border-slate-200 bg-white p-4 shadow-sm sm:p-5">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="truncate text-xs font-medium text-slate-500">{label}</p>
          <p className="mt-2 text-2xl font-bold tabular-nums tracking-tight text-slate-900">
            {value == null ? '—' : Number(value).toLocaleString()}
          </p>
          {hint && <p className="mt-1 text-[10px] text-slate-500">{hint}</p>}
        </div>
        <div className={`rounded-lg p-2.5 ${tones[tone] || tones.emerald}`}>
          <Icon className="h-4 w-4" />
        </div>
      </div>
    </article>
  );
}
