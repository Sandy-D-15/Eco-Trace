import React from 'react';
import { CalendarDays, MapPin, Recycle } from 'lucide-react';
import SimilarityScore from './SimilarityScore';

function ReportPanel({ title, report }) {
  return (
    <section className="min-w-0 rounded-xl border border-slate-200 bg-white">
      <div className="border-b border-slate-100 px-4 py-3">
        <p className="text-[11px] font-semibold uppercase tracking-wide text-emerald-700">{title}</p>
        <h3 className="mt-1 text-sm font-bold text-slate-900">{report?.title || 'Report details unavailable'}</h3>
        <p className="mt-1 font-mono text-xs text-slate-500">
          {report?.report_code || `Report #${report?.id ?? '—'}`}
        </p>
      </div>
      <div className="space-y-4 p-4">
        {report?.media?.length > 0 ? (
          <div className="grid grid-cols-2 gap-2">
            {report.media.map((media) => (
              <a key={media.id} href={media.url} target="_blank" rel="noreferrer">
                <img
                  src={media.url}
                  alt={media.file_name || report.title}
                  className="h-32 w-full rounded-lg border border-slate-200 bg-slate-50 object-cover"
                />
              </a>
            ))}
          </div>
        ) : (
          <div className="flex h-24 items-center justify-center rounded-lg border border-dashed border-slate-200 text-xs text-slate-400">
            No report photographs
          </div>
        )}
        <p className="min-h-10 text-sm leading-6 text-slate-600">
          {report?.description || 'No description supplied.'}
        </p>
        <div className="grid grid-cols-1 gap-3 text-xs sm:grid-cols-2">
          <div className="flex items-start gap-2 text-slate-600">
            <Recycle className="mt-0.5 h-4 w-4 shrink-0 text-emerald-700" />
            <span><strong>Category:</strong> {report?.waste_category || 'Unavailable'}</span>
          </div>
          <div className="flex items-start gap-2 text-slate-600">
            <CalendarDays className="mt-0.5 h-4 w-4 shrink-0 text-emerald-700" />
            <span>
              <strong>Submitted:</strong>{' '}
              {report?.created_at ? new Date(report.created_at).toLocaleString() : 'Unavailable'}
            </span>
          </div>
          <div className="flex items-start gap-2 text-slate-600 sm:col-span-2">
            <MapPin className="mt-0.5 h-4 w-4 shrink-0 text-emerald-700" />
            <span>
              <strong>Location:</strong>{' '}
              {report?.latitude == null || report?.longitude == null
                ? 'Unavailable'
                : `${report.latitude}, ${report.longitude}`}
              {report?.address ? ` · ${report.address}` : ''}
            </span>
          </div>
        </div>
      </div>
    </section>
  );
}

export default function ComparisonView({ match }) {
  return (
    <div className="space-y-5">
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <ReportPanel title="Submitted report" report={match.source_report} />
        <ReportPanel title="Potential match" report={match.matched_report} />
      </div>
      <section className="rounded-xl border border-slate-200 bg-white p-5">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 className="text-sm font-bold text-slate-900">Similarity breakdown</h3>
            <p className="mt-1 text-xs text-slate-500">
              An explainable review score, not a calibrated probability.
            </p>
          </div>
          <div className="rounded-lg bg-slate-50 px-3 py-2 text-right">
            <span className="block text-2xl font-bold tabular-nums text-slate-900">
              {Number(match.overall_score).toFixed(1)}
              <span className="text-sm font-medium text-slate-400">/100</span>
            </span>
            <span className="text-[10px] text-slate-500">Overall score</span>
          </div>
        </div>
        <div className="grid grid-cols-1 gap-x-8 gap-y-4 sm:grid-cols-2">
          <SimilarityScore label="Text similarity" score={match.text_similarity} scale={100} />
          <SimilarityScore label="Geographic proximity" score={match.geo_similarity} scale={100} />
          <SimilarityScore label="Category match" score={match.category_similarity} scale={100} />
          <SimilarityScore label="Time relevance" score={match.time_similarity} scale={100} />
        </div>
        <p className="mt-4 border-t border-slate-100 pt-3 text-xs text-slate-500">
          Distance between report coordinates:{' '}
          <strong className="text-slate-700">
            {match.distance_meters == null ? 'not available' : `${match.distance_meters} metres`}
          </strong>
        </p>
      </section>
    </div>
  );
}
