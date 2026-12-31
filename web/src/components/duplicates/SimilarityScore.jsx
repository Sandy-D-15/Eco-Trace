import React from 'react';

export default function SimilarityScore({ label, score, scale = 1, compact = false }) {
  const percent = Math.max(0, Math.min(100, Number(score || 0) * scale));
  const color =
    percent >= 80
      ? 'bg-rose-500'
      : percent >= 60
        ? 'bg-amber-500'
        : 'bg-emerald-600';

  return (
    <div className={compact ? 'space-y-1' : 'space-y-2'}>
      <div className="flex items-center justify-between gap-3 text-xs">
        <span className="font-medium text-slate-600">{label}</span>
        <span className="font-semibold tabular-nums text-slate-800">{percent.toFixed(0)}%</span>
      </div>
      <div
        className="h-2 overflow-hidden rounded-full bg-slate-100"
        role="progressbar"
        aria-label={label}
        aria-valuenow={Math.round(percent)}
        aria-valuemin={0}
        aria-valuemax={100}
      >
        <div className={`h-full rounded-full ${color}`} style={{ width: `${percent}%` }} />
      </div>
    </div>
  );
}
