import React from 'react';

const colors = {
  pending: 'border-amber-200 bg-amber-50 text-amber-800',
  'under review': 'border-blue-200 bg-blue-50 text-blue-800',
  approved: 'border-emerald-200 bg-emerald-50 text-emerald-800',
  rejected: 'border-rose-200 bg-rose-50 text-rose-800',
  assigned: 'border-violet-200 bg-violet-50 text-violet-800',
  collected: 'border-teal-200 bg-teal-50 text-teal-800',
  resolved: 'border-slate-200 bg-slate-100 text-slate-700',
};

export default function ReportStatusBadge({ status }) {
  return (
    <span className={`inline-flex whitespace-nowrap rounded-full border px-2 py-1 text-[10px] font-semibold ${
      colors[String(status || '').toLowerCase()] || 'border-slate-200 bg-slate-50 text-slate-600'
    }`}>
      {status || 'Unknown'}
    </span>
  );
}
