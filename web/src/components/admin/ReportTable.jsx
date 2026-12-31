import React from 'react';
import { ChevronRight, MapPin } from 'lucide-react';
import ReportStatusBadge from './ReportStatusBadge';

export default function ReportTable({ reports, onSelect }) {
  if (!reports.length) {
    return (
      <div className="p-10 text-center">
        <p className="text-sm font-semibold text-slate-800">No reports match these filters</p>
        <p className="mt-1 text-xs text-slate-500">Try broadening the search or date range.</p>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[780px] border-collapse text-left">
        <thead>
          <tr className="border-b border-slate-100 bg-slate-50 text-[10px] uppercase tracking-wide text-slate-500">
            <th className="px-4 py-3 font-semibold">Report</th>
            <th className="px-4 py-3 font-semibold">Category</th>
            <th className="px-4 py-3 font-semibold">Resident</th>
            <th className="px-4 py-3 font-semibold">Location</th>
            <th className="px-4 py-3 font-semibold">Priority</th>
            <th className="px-4 py-3 font-semibold">Status</th>
            <th className="px-4 py-3 font-semibold">Submitted</th>
            <th className="px-4 py-3" />
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {reports.map((report) => (
            <tr
              key={report.id}
              onClick={() => onSelect(report.id)}
              className="cursor-pointer hover:bg-emerald-50/40"
            >
              <td className="px-4 py-3">
                <div className="font-mono text-[10px] font-semibold text-slate-500">{report.report_code}</div>
                <div className="mt-0.5 max-w-52 truncate text-xs font-semibold text-slate-900">{report.title}</div>
              </td>
              <td className="px-4 py-3 text-xs text-slate-700">{report.waste_category}</td>
              <td className="px-4 py-3 text-xs text-slate-600">{report.resident_name || '—'}</td>
              <td className="max-w-40 px-4 py-3 text-xs text-slate-600">
                <span className="flex items-center gap-1 truncate">
                  <MapPin className="h-3 w-3 shrink-0 text-slate-400" />
                  {report.address || (
                    report.latitude == null || report.longitude == null
                      ? 'No coordinates'
                      : `${report.latitude.toFixed(4)}, ${report.longitude.toFixed(4)}`
                  )}
                </span>
              </td>
              <td className="px-4 py-3">
                <span className={`text-[10px] font-semibold capitalize ${report.priority === 'urgent' ? 'text-rose-700' : report.priority === 'high' ? 'text-amber-700' : 'text-slate-600'}`}>
                  {report.priority}
                </span>
              </td>
              <td className="px-4 py-3"><ReportStatusBadge status={report.status} /></td>
              <td className="whitespace-nowrap px-4 py-3 text-[10px] text-slate-500">
                {report.created_at ? new Date(report.created_at).toLocaleDateString() : '—'}
              </td>
              <td className="px-4 py-3 text-slate-400"><ChevronRight className="h-4 w-4" /></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
