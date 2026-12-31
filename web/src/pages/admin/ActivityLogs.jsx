import React, { useEffect, useMemo, useState } from 'react';
import { LoaderCircle, RefreshCw, Search } from 'lucide-react';
import adminService from '../../services/adminService';
import { Button } from '../../components/ui/Button';
import { EmptyState } from '../../components/ui/EmptyState';
import { Skeleton } from '../../components/ui/Skeleton';
import { useToast } from '../../components/ui/Toast';

export default function ActivityLogs({ onViewReport }) {
  const [activities, setActivities] = useState([]);
  const [search, setSearch] = useState('');
  const [eventType, setEventType] = useState('all');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const { toast } = useToast();

  const load = async () => {
    setLoading(true);
    setError('');
    try {
      setActivities(await adminService.getActivity(100));
    } catch (requestError) {
      const message = requestError.response?.data?.message || 'The activity log could not be loaded.';
      setError(message);
      toast({ type: 'danger', title: 'Activity log unavailable', message });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const eventTypes = useMemo(
    () => [...new Set(activities.map((entry) => entry.event).filter(Boolean))].sort(),
    [activities],
  );
  const filtered = useMemo(() => {
    const needle = search.trim().toLowerCase();
    return activities.filter((entry) => {
      const matchesType = eventType === 'all' || entry.event === eventType;
      const text = [entry.event, entry.actor, entry.report_code, entry.title, entry.reason]
        .filter(Boolean)
        .join(' ')
        .toLowerCase();
      return matchesType && (!needle || text.includes(needle));
    });
  }, [activities, eventType, search]);

  return (
    <div className="space-y-5">
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-emerald-800">Audit trail</p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-slate-900">Report activity</h1>
          <p className="mt-1 text-sm text-slate-500">Recent report submissions, status changes and duplicate decisions.</p>
        </div>
        <Button variant="outline" size="sm" onClick={load} loading={loading}><RefreshCw className="h-3.5 w-3.5" />Refresh</Button>
      </header>

      <section className="grid grid-cols-1 gap-3 rounded-xl border border-slate-200 bg-white p-4 sm:grid-cols-[1fr_16rem]">
        <label className="relative">
          <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input aria-label="Search activity log" value={search} onChange={(event) => setSearch(event.target.value)} maxLength={100} placeholder="Search event, actor, report or reason" className="w-full rounded-lg border border-slate-200 py-2 pl-9 pr-3 text-xs outline-none focus:border-emerald-600" />
        </label>
        <select aria-label="Filter activity type" value={eventType} onChange={(event) => setEventType(event.target.value)} className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs text-slate-700">
          <option value="all">All activity types</option>
          {eventTypes.map((type) => <option key={type}>{type}</option>)}
        </select>
      </section>

      {error && <div role="alert" className="rounded-lg border border-danger-200 bg-danger-50 px-4 py-3 text-sm text-danger-700"><div>{error}</div><Button variant="outline" size="sm" onClick={load} className="mt-3">Retry</Button></div>}
      <section className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        {loading && !activities.length ? (
          <Skeleton className="h-72" />
        ) : filtered.length ? (
          <div className="divide-y divide-slate-100">
            {filtered.map((entry) => (
              <article key={entry.id} className="flex flex-wrap items-start gap-3 px-4 py-4 sm:px-5">
                <span className="mt-1.5 h-2.5 w-2.5 shrink-0 rounded-full bg-emerald-600" />
                <div className="min-w-0 flex-1">
                  <p className="text-xs font-semibold text-slate-900">{entry.event}</p>
                  <div className="mt-1 flex flex-wrap items-center gap-x-2 gap-y-1 text-[10px] text-slate-500">
                    <span>{entry.actor || 'System'}</span><span>·</span>
                    {entry.report_id ? (
                      <button type="button" onClick={() => onViewReport(entry.report_id)} className="font-mono text-emerald-800 hover:underline">
                        {entry.report_code || 'Open report'}
                      </button>
                    ) : <span>{entry.report_code || 'No report reference'}</span>}
                    {entry.title && <><span>·</span><span className="max-w-64 truncate">{entry.title}</span></>}
                    <span>·</span><time dateTime={entry.created_at || undefined}>{entry.created_at ? new Date(entry.created_at).toLocaleString() : 'Unknown time'}</time>
                  </div>
                  {entry.reason && <p className="mt-2 rounded-md bg-slate-50 px-3 py-2 text-xs text-slate-600">{entry.reason}</p>}
                </div>
                {entry.status && <span className="shrink-0 rounded-full bg-slate-100 px-2 py-1 text-[10px] font-medium text-slate-600">{entry.status}</span>}
              </article>
            ))}
          </div>
        ) : (
          <EmptyState title={activities.length ? 'No matching activity' : 'No activity recorded'} description={activities.length ? 'Adjust the search or event type.' : 'Report and review activity will appear here.'} />
        )}
        <div className="border-t border-slate-100 px-4 py-3 text-[10px] text-slate-500">
          Showing up to 100 most recent entries.
        </div>
      </section>
    </div>
  );
}
