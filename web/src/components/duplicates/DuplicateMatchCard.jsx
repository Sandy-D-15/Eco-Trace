import React from 'react';
import { AlertTriangle, ArrowUpRight, MapPin, Clock3 } from 'lucide-react';

export default function DuplicateMatchCard({ match, onClick, highThreshold = 80 }) {
  const report = match.source_report;
  const otherReport = match.matched_report;
  const highLikelihood = match.overall_score >= highThreshold;

  return (
    <button
      type="button"
      onClick={onClick}
      className="w-full rounded-xl border border-slate-200 bg-white p-5 text-left shadow-sm transition hover:border-emerald-300 hover:shadow-md focus:outline-none focus:ring-2 focus:ring-emerald-600"
    >
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="min-w-0">
          <div className="mb-2 flex flex-wrap items-center gap-2">
            <span className="font-mono text-xs font-semibold text-slate-500">
              {report?.report_code || `Report #${match.source_report_id}`}
            </span>
            <span className={`inline-flex items-center gap-1 rounded-full border px-2 py-1 text-[11px] font-semibold ${
              highLikelihood
                ? 'border-rose-200 bg-rose-50 text-rose-800'
                : 'border-amber-200 bg-amber-50 text-amber-800'
            }`}>
              {highLikelihood && <AlertTriangle className="h-3 w-3" />}
              {highLikelihood ? 'High likelihood' : 'Possible match'}
            </span>
          </div>
          <h3 className="truncate text-sm font-bold text-slate-900">
            {report?.title || 'Waste report'}
          </h3>
          <p className="mt-1 text-xs text-slate-500">
            Compared with {otherReport?.report_code || `Report #${match.matched_report_id}`}
            {otherReport?.title ? ` · ${otherReport.title}` : ''}
          </p>
        </div>
        <div className="flex items-center gap-3">
          <div className="text-right">
            <div className="text-2xl font-bold tabular-nums text-slate-900">
              {Number(match.overall_score).toFixed(0)}
              <span className="text-sm font-medium text-slate-400">/100</span>
            </div>
            <div className="text-[10px] text-slate-500">similarity score</div>
          </div>
          <ArrowUpRight className="h-4 w-4 text-slate-400" />
        </div>
      </div>
      <div className="mt-4 flex flex-wrap items-center gap-x-5 gap-y-2 border-t border-slate-100 pt-3 text-xs text-slate-500">
        <span className="inline-flex items-center gap-1.5">
          <MapPin className="h-3.5 w-3.5" />
          {match.distance_meters == null ? 'Location unavailable' : `${match.distance_meters} m apart`}
        </span>
        <span className="inline-flex items-center gap-1.5">
          <Clock3 className="h-3.5 w-3.5" />
          {match.created_at ? new Date(match.created_at).toLocaleDateString() : 'Date unavailable'}
        </span>
        <span className="ml-auto rounded-full bg-slate-100 px-2 py-1 font-medium text-slate-600">
          {match.review_status}
        </span>
      </div>
    </button>
  );
}
