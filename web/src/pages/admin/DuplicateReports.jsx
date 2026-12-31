import React, { useCallback, useEffect, useState } from 'react';
import { CalendarDays, Filter, LoaderCircle, Search, ShieldAlert } from 'lucide-react';
import DuplicateMatchCard from '../../components/duplicates/DuplicateMatchCard';
import duplicateService from '../../services/duplicateService';
import DuplicateReportDetails from './DuplicateReportDetails';
import { Button } from '../../components/ui/Button';
import { EmptyState } from '../../components/ui/EmptyState';
import { Skeleton } from '../../components/ui/Skeleton';
import { useToast } from '../../components/ui/Toast';

export default function DuplicateReports() {
  const [matches, setMatches] = useState([]);
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(1);
  const [total, setTotal] = useState(0);
  const [thresholds, setThresholds] = useState({ possible: 60, high: 80 });
  const [selectedMatchId, setSelectedMatchId] = useState(null);
  const [filters, setFilters] = useState({
    search: '',
    status: 'Pending Review',
    likelihood: 'all',
    dateFrom: '',
    dateTo: '',
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const { toast } = useToast();

  const loadMatches = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const result = await duplicateService.getPendingReviews({
        ...filters,
        page,
      });
      setMatches(result.matches || []);
      setTotal(result.total || 0);
      setPages(result.pages || 1);
      if (result.thresholds) setThresholds(result.thresholds);
    } catch (requestError) {
      const message = requestError.response?.data?.message || 'Unable to load duplicate reviews.';
      setError(message);
      toast({ type: 'danger', title: 'Duplicate reviews unavailable', message });
    } finally {
      setLoading(false);
    }
  }, [filters, page]);

  useEffect(() => {
    loadMatches();
  }, [loadMatches]);

  const updateFilter = (key, value) => {
    setPage(1);
    setFilters((current) => ({ ...current, [key]: value }));
  };

  if (selectedMatchId !== null) {
    return (
      <DuplicateReportDetails
        matchId={selectedMatchId}
        onBack={() => setSelectedMatchId(null)}
        onReviewed={loadMatches}
      />
    );
  }

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-emerald-700">Waste report integrity</p>
          <h1 className="mt-1 text-2xl font-bold text-slate-900">Duplicate report review</h1>
          <p className="mt-1 max-w-2xl text-sm text-slate-500">
            Review potentially related reports. A similarity score is a triage signal, not a probability.
          </p>
        </div>
        <div className="flex items-center gap-2 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-xs font-semibold text-emerald-900">
          <ShieldAlert className="h-4 w-4" />
          Reports are never removed automatically
        </div>
      </header>

      <section className="grid grid-cols-1 gap-3 rounded-xl border border-slate-200 bg-white p-4 md:grid-cols-2 xl:grid-cols-5">
        <label className="relative xl:col-span-2">
          <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input
            aria-label="Search duplicate reports"
            value={filters.search}
            onChange={(event) => updateFilter('search', event.target.value)}
            placeholder="Search title, category or report code"
            className="w-full rounded-lg border border-slate-200 py-2 pl-9 pr-3 text-sm outline-none focus:border-emerald-600 focus:ring-1 focus:ring-emerald-600"
          />
        </label>
        <label className="flex items-center gap-2 rounded-lg border border-slate-200 px-3">
          <Filter className="h-4 w-4 shrink-0 text-slate-400" />
          <select
            aria-label="Duplicate review status"
            value={filters.status}
            onChange={(event) => updateFilter('status', event.target.value)}
            className="w-full bg-transparent py-2 text-sm text-slate-700 outline-none"
          >
            <option>Pending Review</option>
            <option>Confirmed Duplicate</option>
            <option>Not Duplicate</option>
            <option>Resolved</option>
            <option value="all">All review statuses</option>
          </select>
        </label>
        <select
          aria-label="Duplicate likelihood"
          value={filters.likelihood}
          onChange={(event) => updateFilter('likelihood', event.target.value)}
          className="rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-700 outline-none focus:border-emerald-600"
        >
          <option value="all">All likelihoods</option>
          <option value="high">High likelihood ({thresholds.high}+)</option>
          <option value="possible">Possible match (from {thresholds.possible})</option>
        </select>
        <div className="grid grid-cols-2 gap-2 md:col-span-2 xl:col-span-5">
          <label className="flex items-center gap-2">
            <CalendarDays className="h-4 w-4 shrink-0 text-slate-400" />
            <span className="text-xs text-slate-500">From</span>
            <input
              aria-label="Duplicate review date from"
              type="date"
              value={filters.dateFrom}
              onChange={(event) => updateFilter('dateFrom', event.target.value)}
              className="min-w-0 flex-1 rounded-lg border border-slate-200 px-2 py-2 text-xs text-slate-700"
            />
          </label>
          <label className="flex items-center gap-2">
            <span className="text-xs text-slate-500">To</span>
            <input
              aria-label="Duplicate review date to"
              type="date"
              value={filters.dateTo}
              onChange={(event) => updateFilter('dateTo', event.target.value)}
              className="min-w-0 flex-1 rounded-lg border border-slate-200 px-2 py-2 text-xs text-slate-700"
            />
          </label>
        </div>
      </section>

      <div className="flex items-center justify-between text-xs text-slate-500">
        <span>{total} match{total === 1 ? '' : 'es'} found</span>
        <span>Page {page} of {Math.max(pages, 1)}</span>
      </div>

      {error && (
        <div role="alert" className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">
          <div>{error}</div>
          <Button variant="outline" size="sm" onClick={loadMatches} className="mt-3">Retry</Button>
        </div>
      )}
      {loading ? (
        <Skeleton className="h-72" />
      ) : matches.length === 0 ? (
        <EmptyState title="No duplicate reviews" description="No reports match the current review filters." />
      ) : matches.length ? (
        <div className="space-y-3">
          {matches.map((match) => (
            <DuplicateMatchCard
              key={match.id}
              match={match}
              highThreshold={thresholds.high}
              onClick={() => setSelectedMatchId(match.id)}
            />
          ))}
          <div className="flex justify-between pt-2">
            <button
              type="button"
              disabled={page <= 1}
              onClick={() => setPage((current) => current - 1)}
              className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 disabled:opacity-40"
            >
              Previous
            </button>
            <button
              type="button"
              disabled={page >= pages}
              onClick={() => setPage((current) => current + 1)}
              className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 disabled:opacity-40"
            >
              Next
            </button>
          </div>
        </div>
      ) : (
        <div className="rounded-xl border border-dashed border-slate-300 bg-white px-6 py-12 text-center">
          <div className="mx-auto flex h-10 w-10 items-center justify-center rounded-full bg-emerald-50 text-emerald-700">
            <ShieldAlert className="h-5 w-5" />
          </div>
          <h2 className="mt-3 text-sm font-semibold text-slate-900">No matching reports</h2>
          <p className="mt-1 text-xs text-slate-500">Try changing the filters or date range.</p>
        </div>
      )}
    </div>
  );
}
