import React from 'react';
import { CalendarDays, Search, SlidersHorizontal } from 'lucide-react';

export default function ReportFilters({ filters, categories, onChange }) {
  const update = (key, value) => onChange({ ...filters, [key]: value });
  const selectClass = 'w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs text-slate-700 outline-none focus:border-emerald-600';
  return (
    <section className="grid grid-cols-1 gap-3 rounded-xl border border-slate-200 bg-white p-4 sm:grid-cols-2 xl:grid-cols-6">
      <label className="relative sm:col-span-2">
        <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
        <input
          aria-label="Search reports"
          value={filters.search}
          maxLength={100}
          onChange={(event) => update('search', event.target.value)}
          placeholder="Search report code, title or description"
          className="w-full rounded-lg border border-slate-200 py-2 pl-9 pr-3 text-xs outline-none focus:border-emerald-600"
        />
      </label>
      <label className="flex items-center gap-2">
        <SlidersHorizontal className="h-4 w-4 shrink-0 text-slate-400" />
        <select aria-label="Filter report category" value={filters.category} onChange={(event) => update('category', event.target.value)} className={selectClass}>
          <option value="all">All categories</option>
          {categories.map((category) => <option key={category} value={category}>{category}</option>)}
        </select>
      </label>
      <select aria-label="Filter report status" value={filters.status} onChange={(event) => update('status', event.target.value)} className={selectClass}>
        <option value="all">All statuses</option>
        {['Pending', 'Under Review', 'Approved', 'Rejected', 'Assigned', 'Collected', 'Resolved'].map((status) => (
          <option key={status} value={status}>{status}</option>
        ))}
      </select>
      <select aria-label="Filter report priority" value={filters.priority} onChange={(event) => update('priority', event.target.value)} className={selectClass}>
        <option value="all">All priorities</option>
        {['urgent', 'high', 'medium', 'low'].map((priority) => (
          <option key={priority} value={priority}>{priority[0].toUpperCase() + priority.slice(1)}</option>
        ))}
      </select>
      <div className="flex items-center gap-2 sm:col-span-2 xl:col-span-6">
        <CalendarDays className="h-4 w-4 shrink-0 text-slate-400" />
        <span className="text-[10px] font-medium text-slate-500">Submitted</span>
        <input
          type="date"
          aria-label="Submitted from"
          value={filters.date_from}
          onChange={(event) => update('date_from', event.target.value)}
          className="rounded-lg border border-slate-200 px-2 py-2 text-xs"
        />
        <span className="text-xs text-slate-400">to</span>
        <input
          type="date"
          aria-label="Submitted to"
          value={filters.date_to}
          onChange={(event) => update('date_to', event.target.value)}
          className="rounded-lg border border-slate-200 px-2 py-2 text-xs"
        />
        <button
          type="button"
          onClick={() => onChange({
            search: '',
            category: 'all',
            status: 'all',
            priority: 'all',
            date_from: '',
            date_to: '',
          })}
          className="ml-auto text-xs font-medium text-emerald-800 hover:underline"
        >
          Clear filters
        </button>
      </div>
    </section>
  );
}
