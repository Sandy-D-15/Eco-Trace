import React, { useEffect, useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  Clock3,
  ClipboardList,
  MapPin,
  RefreshCw,
  Search,
  ShieldAlert,
  TrendingUp,
} from 'lucide-react';
import adminService from '../../services/adminService';
import StatCard from '../../components/admin/StatCard';
import ReportStatusBadge from '../../components/admin/ReportStatusBadge';
import ReportTrendChart from '../../components/admin/Charts/ReportTrendChart';
import CategoryChart from '../../components/admin/Charts/CategoryChart';
import StatusChart from '../../components/admin/Charts/StatusChart';
import { Button } from '../../components/ui/Button';
import { Card } from '../../components/ui/Card';
import { EmptyState } from '../../components/ui/EmptyState';
import { Skeleton } from '../../components/ui/Skeleton';
import { useToast } from '../../components/ui/Toast';

function Panel({ title, action, children, className = '' }) {
  return (
    <Card className={`min-w-0 p-4 sm:p-5 ${className}`}>
      <div className="mb-4 flex items-center justify-between gap-3">
        <h2 className="text-sm font-bold text-slate-900">{title}</h2>
        {action}
      </div>
      {children}
    </Card>
  );
}

export default function AdminDashboard({ onNavigate, onViewReport }) {
  const [overview, setOverview] = useState(null);
  const [trends, setTrends] = useState([]);
  const [categories, setCategories] = useState([]);
  const [statuses, setStatuses] = useState([]);
  const [activity, setActivity] = useState([]);
  const [reports, setReports] = useState([]);
  const [interval, setInterval] = useState('day');
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const { toast } = useToast();

  const load = async () => {
    setLoading(true);
    setError('');
    try {
      const [overviewData, trendData, categoryData, statusData, activityData, reportData] =
        await Promise.all([
          adminService.getOverview(),
          adminService.getTrends({
            interval,
            date_from: dateFrom || undefined,
            date_to: dateTo || undefined,
          }),
          adminService.getCategories(),
          adminService.getStatuses(),
          adminService.getActivity(8),
          adminService.getReports({ page: 1, per_page: 6 }),
        ]);
      setOverview(overviewData);
      setTrends(trendData.points || []);
      setCategories(categoryData || []);
      setStatuses(statusData || []);
      setActivity(activityData || []);
      setReports(reportData.reports || []);
    } catch (requestError) {
      const message = requestError.response?.data?.message || 'Dashboard data could not be loaded.';
      setError(message);
      toast({ type: 'danger', title: 'Dashboard unavailable', message });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [interval, dateFrom, dateTo]);

  const stats = overview ? [
    { label: 'Total waste reports', value: overview.total_reports, icon: ClipboardList, tone: 'emerald' },
    { label: 'Pending reviews', value: overview.pending_reviews, icon: Clock3, tone: 'amber' },
    { label: 'Approved reports', value: overview.approved_reports, icon: CheckCircle2, tone: 'blue' },
    { label: 'Under review', value: overview.under_review, icon: Search, tone: 'violet' },
    { label: 'Completed collections', value: overview.completed_collections, icon: TrendingUp, tone: 'emerald' },
    { label: 'Potential duplicates', value: overview.potential_duplicates, icon: ShieldAlert, tone: 'rose' },
  ] : [];
  const duplicateSummary = overview?.duplicates;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-emerald-800">Municipal waste operations</p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-slate-900">Good day, Administrator</h1>
          <p className="mt-1 text-sm text-slate-500">A current view of reports, review workload and collection activity.</p>
        </div>
        <Button variant="outline" size="sm" onClick={load} loading={loading}>
          <RefreshCw className={`h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} /> Refresh data
        </Button>
      </div>

      {error && <div role="alert" className="rounded-lg border border-danger-200 bg-danger-50 px-4 py-3 text-sm text-danger-700 dark:border-danger-500/30 dark:bg-danger-500/10"><div>{error}</div><Button variant="outline" size="sm" onClick={load} className="mt-3">Retry</Button></div>}
      {loading && !overview ? (
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">{[1,2,3,4,5,6].map((item) => <Skeleton key={item} className="h-28" />)}</div>
      ) : (
        <>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-6">
            {stats.map((stat) => <StatCard key={stat.label} {...stat} />)}
          </div>

          <div className="grid grid-cols-1 gap-4 xl:grid-cols-[1.6fr_1fr]">
            <Panel
              title="Waste report trends"
              action={
                <select aria-label="Dashboard trend interval" value={interval} onChange={(event) => setInterval(event.target.value)} className="rounded-md border border-slate-200 bg-white px-2 py-1.5 text-[10px] text-slate-700">
                  <option value="day">Daily</option>
                  <option value="week">Weekly</option>
                  <option value="month">Monthly</option>
                </select>
              }
            >
              <div className="mb-3 flex flex-wrap items-center gap-2">
                <input type="date" aria-label="Trend from date" value={dateFrom} onChange={(event) => setDateFrom(event.target.value)} className="rounded-md border border-slate-200 px-2 py-1.5 text-[10px]" />
                <span className="text-[10px] text-slate-400">to</span>
                <input type="date" aria-label="Trend to date" value={dateTo} onChange={(event) => setDateTo(event.target.value)} className="rounded-md border border-slate-200 px-2 py-1.5 text-[10px]" />
              </div>
              <ReportTrendChart data={trends} />
            </Panel>
            <Panel title="Waste category distribution">
              <CategoryChart data={categories} />
            </Panel>
          </div>

          <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
            <Panel title="Report status overview">
              <StatusChart data={statuses} />
            </Panel>
            <Panel
              title="Duplicate review queue"
              action={<button type="button" onClick={() => onNavigate('duplicates')} className="text-[10px] font-semibold text-emerald-800 hover:underline">Open reviews</button>}
            >
              {duplicateSummary ? (
                <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
                  {[
                    ['Pending review', duplicateSummary.pending_review, 'text-amber-800'],
                    ['High likelihood', duplicateSummary.high_likelihood, 'text-rose-800'],
                    ['Possible matches', duplicateSummary.possible, 'text-slate-700'],
                    ['Confirmed', duplicateSummary.confirmed, 'text-emerald-800'],
                    ['Not duplicate', duplicateSummary.not_duplicate, 'text-slate-600'],
                  ].map(([label, count, color]) => (
                    <div key={label} className="rounded-lg border border-slate-100 bg-slate-50 p-3">
                      <div className={`text-xl font-bold tabular-nums ${color}`}>{Number(count).toLocaleString()}</div>
                      <div className="mt-1 text-[10px] text-slate-500">{label}</div>
                    </div>
                  ))}
                  <div className="col-span-2 flex items-center gap-2 rounded-lg border border-slate-100 p-3 text-[10px] text-slate-500 sm:col-span-1">
                    <AlertTriangle className="h-4 w-4 shrink-0 text-amber-700" />
                    Scores guide review; they are not probabilities.
                  </div>
                </div>
              ) : <p className="text-xs text-slate-500">Duplicate metrics are unavailable.</p>}
            </Panel>
          </div>

          <div className="grid grid-cols-1 gap-4 xl:grid-cols-[1.45fr_1fr]">
            <Panel
              title="Recent waste reports"
              action={<button type="button" onClick={() => onNavigate('reports')} className="text-[10px] font-semibold text-emerald-800 hover:underline">View all reports</button>}
            >
              {reports.length ? (
                <div className="divide-y divide-slate-100">
                  {reports.map((report) => (
                    <button key={report.id} type="button" onClick={() => onViewReport(report.id)} className="flex w-full items-center gap-3 py-3 text-left hover:bg-slate-50">
                      <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-emerald-50 text-emerald-800"><MapPin className="h-4 w-4" /></div>
                      <div className="min-w-0 flex-1">
                        <div className="truncate text-xs font-semibold text-slate-900">{report.title}</div>
                        <div className="mt-1 truncate font-mono text-[10px] text-slate-500">{report.report_code} · {report.waste_category}</div>
                      </div>
                      <ReportStatusBadge status={report.status} />
                    </button>
                  ))}
                </div>
              ) : <EmptyState title="No reports found" description="Reports will appear here after residents submit them." />}
            </Panel>

            <Panel title="Recent activity" action={<button type="button" onClick={() => onNavigate('activity')} className="text-[10px] font-semibold text-emerald-800 hover:underline">View log</button>}>
              {activity.length ? (
                <ol className="space-y-4">
                  {activity.slice(0, 6).map((item) => (
                    <li key={item.id} className="flex gap-3">
                      <span className="mt-1.5 h-2 w-2 shrink-0 rounded-full bg-emerald-600" />
                      <div className="min-w-0 flex-1">
                        <p className="text-xs font-semibold text-slate-800">{item.event}</p>
                        <button type="button" onClick={() => onViewReport(item.report_id)} className="mt-0.5 max-w-full truncate text-left text-[10px] text-emerald-800 hover:underline">
                          {item.report_code || 'Report'} · {item.title || ''}
                        </button>
                        <p className="mt-1 text-[10px] text-slate-500">
                          {item.actor ? `${item.actor} · ` : ''}{item.created_at ? new Date(item.created_at).toLocaleString() : ''}
                        </p>
                      </div>
                    </li>
                  ))}
                </ol>
              ) : <EmptyState title="No recent activity" description="Report and review activity will appear here." />}
            </Panel>
          </div>
        </>
      )}
    </div>
  );
}
