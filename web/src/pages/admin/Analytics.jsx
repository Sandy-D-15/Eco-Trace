import React, { useState, useEffect } from 'react';
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import {
  BarChart3,
  TrendingUp,
  Calendar,
  CheckCircle2,
  Clock,
  Truck,
  Users,
  Coins,
  Scale,
  RefreshCw,
  AlertCircle,
} from 'lucide-react';
import analyticsService from '../../services/analyticsService';
import { Button } from '../../components/ui/Button';
import { EmptyState } from '../../components/ui/EmptyState';
import { Skeleton } from '../../components/ui/Skeleton';
import { useToast } from '../../components/ui/Toast';
import { colors } from '../../theme/colors';

const CATEGORY_COLORS = [colors.primary, colors.primaryLight, colors.primaryLight, colors.primaryLight, colors.info, colors.sky, colors.warning, colors.danger];
const PRIORITY_COLORS = {
  Low: colors.success,
  Medium: colors.warning,
  High: colors.orange,
  Urgent: colors.danger,
  Critical: colors.rose,
};

export default function Analytics() {
  const [range, setRange] = useState('30d');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [data, setData] = useState(null);
  const { toast } = useToast();

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await analyticsService.getOverview({
        range,
        start_date: range === 'custom' ? startDate : undefined,
        end_date: range === 'custom' ? endDate : undefined,
      });
      setData(res);
    } catch (err) {
      const message = err.response?.data?.message || err.message || 'Failed to load analytics.';
      setError(message);
      toast({ type: 'danger', title: 'Analytics unavailable', message });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [range]);

  const handleCustomApply = (e) => {
    e.preventDefault();
    if (startDate && endDate) {
      fetchData();
    }
  };

  const kpis = data?.kpis || {};
  const trends = data?.trends || [];
  const categories = data?.categories || [];
  const priorities = data?.priorities || [];
  const leaderboard = data?.worker_leaderboard || [];

  if (loading && !data) return <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">{[1,2,3,4].map((item) => <Skeleton key={item} className="h-32" />)}</div>;
  if (error) return <div role="alert" className="rounded-xl border border-danger-200 bg-danger-50 p-5 text-danger-700"><div>{error}</div><Button variant="outline" size="sm" onClick={fetchData} className="mt-3">Retry</Button></div>;
  if (!data) return <EmptyState title="No analytics available" description="Analytics data will appear after reports are recorded." />;

  return (
    <div className="space-y-6 pb-12 font-sans text-slate-800">
      {/* Top Header & Range Controls */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between border-b border-slate-200 pb-5">
        <div>
          <div className="flex items-center gap-2">
            <span className="rounded-lg bg-emerald-600/10 p-2 text-emerald-700">
              <BarChart3 className="h-5 w-5" />
            </span>
            <h2 className="text-xl font-bold text-slate-900">Municipal Waste Analytics</h2>
          </div>
          <p className="mt-1 text-xs text-slate-500">
            Real-time relational performance metrics, collection trends, and operational KPIs.
          </p>
        </div>

        {/* Range Selector */}
        <div className="flex flex-wrap items-center gap-2">
          {['today', '7d', '30d', '90d', 'all', 'custom'].map((key) => (
            <button
              key={key}
              type="button"
              onClick={() => setRange(key)}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold uppercase tracking-wider transition ${
                range === key
                  ? 'bg-emerald-600 text-white shadow-sm'
                  : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-50'
              }`}
            >
              {key === 'today' ? 'Today' : key === 'all' ? 'All Time' : key}
            </button>
          ))}
          <button
            type="button"
            onClick={fetchData}
            title="Refresh Data"
            aria-label="Refresh analytics"
            className="rounded-lg border border-slate-200 bg-white p-2 text-slate-500 hover:bg-slate-50 hover:text-slate-800"
          >
            <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      {/* Custom Date Inputs if range is 'custom' */}
      {range === 'custom' && (
        <form onSubmit={handleCustomApply} className="flex flex-wrap items-center gap-3 rounded-xl border border-slate-200 bg-slate-50 p-3">
          <Calendar className="h-4 w-4 text-slate-400" />
          <span className="text-xs font-medium text-slate-600">From:</span>
          <input
            aria-label="Analytics start date"
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs outline-none focus:border-emerald-600"
            required
          />
          <span className="text-xs font-medium text-slate-600">To:</span>
          <input
            aria-label="Analytics end date"
            type="date"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
            className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs outline-none focus:border-emerald-600"
            required
          />
          <button
            type="submit"
            className="rounded-lg bg-emerald-600 px-3 py-1 text-xs font-bold text-white hover:bg-emerald-700"
          >
            Apply Range
          </button>
        </form>
      )}

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 p-4 text-xs text-rose-800">
          <AlertCircle className="h-4 w-4 shrink-0 text-rose-600" />
          <span>{error}</span>
        </div>
      )}

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-6">
        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="flex items-center justify-between text-slate-500 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">Reports</span>
            <span className="rounded-md bg-blue-50 p-1 text-blue-600">
              <TrendingUp className="h-4 w-4" />
            </span>
          </div>
          <div className="text-2xl font-black text-slate-900">{kpis.total_reports ?? 0}</div>
          <div className="mt-1 text-[11px] text-slate-500">
            {kpis.pending_reports ?? 0} pending action
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="flex items-center justify-between text-slate-500 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">Resolution</span>
            <span className="rounded-md bg-emerald-50 p-1 text-emerald-600">
              <CheckCircle2 className="h-4 w-4" />
            </span>
          </div>
          <div className="text-2xl font-black text-emerald-600">
            {kpis.resolution_rate ?? 0}%
          </div>
          <div className="mt-1 text-[11px] text-slate-500">
            {kpis.resolved_reports ?? 0} resolved
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="flex items-center justify-between text-slate-500 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">Collected</span>
            <span className="rounded-md bg-teal-50 p-1 text-teal-600">
              <Scale className="h-4 w-4" />
            </span>
          </div>
          <div className="text-2xl font-black text-slate-900">
            {kpis.total_waste_collected_kg ?? 0} <span className="text-xs font-normal text-slate-400">kg</span>
          </div>
          <div className="mt-1 text-[11px] text-slate-500">
            Verified weight
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="flex items-center justify-between text-slate-500 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">Turnaround</span>
            <span className="rounded-md bg-amber-50 p-1 text-amber-600">
              <Clock className="h-4 w-4" />
            </span>
          </div>
          <div className="text-2xl font-black text-slate-900">
            {kpis.average_turnaround_hours ?? 0} <span className="text-xs font-normal text-slate-400">hrs</span>
          </div>
          <div className="mt-1 text-[11px] text-slate-500">
            Avg report-to-close
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="flex items-center justify-between text-slate-500 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">Fleet & Teams</span>
            <span className="rounded-md bg-indigo-50 p-1 text-indigo-600">
              <Truck className="h-4 w-4" />
            </span>
          </div>
          <div className="text-2xl font-black text-slate-900">
            {kpis.active_vehicles_count ?? 0} <span className="text-xs font-normal text-slate-400">veh</span>
          </div>
          <div className="mt-1 text-[11px] text-slate-500">
            {kpis.active_workers_count ?? 0} active workers
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="flex items-center justify-between text-slate-500 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">EcoPoints</span>
            <span className="rounded-md bg-amber-50 p-1 text-amber-500">
              <Coins className="h-4 w-4" />
            </span>
          </div>
          <div className="text-2xl font-black text-amber-600">
            {kpis.total_reward_points_awarded ?? 0}
          </div>
          <div className="mt-1 text-[11px] text-slate-500">
            Citizen incentives
          </div>
        </div>
      </div>

      {/* Charts Section: Row 1 - Time-Series Activity & Collected Volume */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Reports Submitted vs Resolved Line Chart */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-sm font-bold text-slate-800">Report Influx & Resolution Trend</h3>
              <p className="text-[11px] text-slate-400">Daily citizen reports vs municipal task completions</p>
            </div>
            <span className="rounded-full bg-slate-100 px-2 py-0.5 text-[10px] font-semibold text-slate-600">
              {trends.length} days
            </span>
          </div>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trends} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke={colors.neutral100} />
                <XAxis dataKey="date" tick={{ fontSize: 10 }} stroke={colors.neutral400} />
                <YAxis tick={{ fontSize: 10 }} stroke={colors.neutral400} />
                <Tooltip contentStyle={{ fontSize: '11px', borderRadius: '8px' }} />
                <Legend wrapperStyle={{ fontSize: '11px' }} />
                <Line type="monotone" dataKey="reports_submitted" name="Reports Influx" stroke={colors.info} strokeWidth={2} dot={{ r: 2 }} />
                <Line type="monotone" dataKey="reports_resolved" name="Resolved" stroke={colors.primaryLight} strokeWidth={2} dot={{ r: 2 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Collected Weight Trend Bar Chart */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-sm font-bold text-slate-800">Daily Waste Collected (kg)</h3>
              <p className="text-[11px] text-slate-400">Total volume cleared by municipal field crews</p>
            </div>
            <span className="rounded-full bg-emerald-50 px-2 py-0.5 text-[10px] font-semibold text-emerald-700">
              {kpis.total_waste_collected_kg || 0} kg Total
            </span>
          </div>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={trends} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke={colors.neutral100} />
                <XAxis dataKey="date" tick={{ fontSize: 10 }} stroke={colors.neutral400} />
                <YAxis tick={{ fontSize: 10 }} stroke={colors.neutral400} />
                <Tooltip contentStyle={{ fontSize: '11px', borderRadius: '8px' }} />
                <Legend wrapperStyle={{ fontSize: '11px' }} />
                <Bar dataKey="waste_collected_kg" name="Collected (kg)" fill={colors.primary} radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Charts Section: Row 2 - Categories Breakdown & Priority Distribution */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Waste Categories Pie */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-4">
            <h3 className="text-sm font-bold text-slate-800">Waste Material Composition</h3>
            <p className="text-[11px] text-slate-400">Breakdown of reported waste types</p>
          </div>
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4 h-64">
            {categories.length > 0 ? (
              <>
                <div className="h-60 w-60">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={categories}
                        dataKey="count"
                        nameKey="category"
                        cx="50%"
                        cy="50%"
                        innerRadius={55}
                        outerRadius={80}
                        paddingAngle={3}
                      >
                        {categories.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={CATEGORY_COLORS[index % CATEGORY_COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip contentStyle={{ fontSize: '11px', borderRadius: '8px' }} />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
                <div className="flex-1 space-y-1.5 max-h-56 overflow-y-auto pr-2">
                  {categories.map((c, idx) => (
                    <div key={c.category} className="flex items-center justify-between text-xs">
                      <div className="flex items-center gap-2">
                        <span
                          className="h-2.5 w-2.5 rounded-full shrink-0"
                          style={{ backgroundColor: CATEGORY_COLORS[idx % CATEGORY_COLORS.length] }}
                        />
                        <span className="font-medium text-slate-700">{c.category}</span>
                      </div>
                      <span className="text-slate-500 font-semibold">{c.count} ({c.percentage}%)</span>
                    </div>
                  ))}
                </div>
              </>
            ) : (
              <div className="text-xs text-slate-400">No category data recorded in this period.</div>
            )}
          </div>
        </div>

        {/* Priority Levels Distribution */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-4">
            <h3 className="text-sm font-bold text-slate-800">Urgency & Priority Distribution</h3>
            <p className="text-[11px] text-slate-400">Dispatch severity distribution across reports</p>
          </div>
          <div className="h-64 w-full">
            {priorities.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={priorities} layout="vertical" margin={{ top: 10, right: 20, left: 20, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke={colors.neutral100} />
                  <XAxis type="number" tick={{ fontSize: 10 }} stroke={colors.neutral400} />
                  <YAxis type="category" dataKey="priority" tick={{ fontSize: 11 }} stroke={colors.neutral400} width={60} />
                  <Tooltip contentStyle={{ fontSize: '11px', borderRadius: '8px' }} />
                  <Bar dataKey="count" name="Reports" radius={[0, 4, 4, 0]}>
                    {priorities.map((p, idx) => (
                      <Cell key={`bar-${idx}`} fill={PRIORITY_COLORS[p.priority] || colors.info} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-xs text-slate-400">
                No priority data recorded in this period.
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Worker Performance Leaderboard Table */}
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-sm font-bold text-slate-800">Worker Operational Leaderboard</h3>
            <p className="text-[11px] text-slate-400">Field crew task completion rates and collected tonnage</p>
          </div>
          <span className="flex items-center gap-1 rounded-full bg-slate-100 px-2.5 py-1 text-[10px] font-bold text-slate-600">
            <Users className="h-3 w-3" />
            {leaderboard.length} Workers Active
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50/50 text-slate-500">
                <th className="py-2.5 px-3 font-semibold uppercase tracking-wider">Worker Name</th>
                <th className="py-2.5 px-3 font-semibold uppercase tracking-wider">Assigned</th>
                <th className="py-2.5 px-3 font-semibold uppercase tracking-wider">Completed</th>
                <th className="py-2.5 px-3 font-semibold uppercase tracking-wider">Completion Rate</th>
                <th className="py-2.5 px-3 font-semibold uppercase tracking-wider">Volume (kg)</th>
                <th className="py-2.5 px-3 font-semibold uppercase tracking-wider">Availability</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {leaderboard.length > 0 ? (
                leaderboard.map((w, idx) => (
                  <tr key={w.worker_id} className="hover:bg-slate-50/60 transition">
                    <td className="py-3 px-3 font-medium text-slate-800">
                      <div className="flex items-center gap-2">
                        <span className="flex h-6 w-6 items-center justify-center rounded-full bg-emerald-100 text-[10px] font-bold text-emerald-800">
                          {idx + 1}
                        </span>
                        <span>{w.worker_name}</span>
                      </div>
                    </td>
                    <td className="py-3 px-3 text-slate-600">{w.assigned_count}</td>
                    <td className="py-3 px-3 font-bold text-emerald-600">{w.completed_count}</td>
                    <td className="py-3 px-3">
                      <div className="flex items-center gap-2">
                        <div className="w-20 bg-slate-100 rounded-full h-1.5 overflow-hidden">
                          <div
                            className="bg-emerald-500 h-1.5 rounded-full"
                            style={{ width: `${Math.min(100, w.completion_rate)}%` }}
                          />
                        </div>
                        <span className="font-semibold text-slate-700">{w.completion_rate}%</span>
                      </div>
                    </td>
                    <td className="py-3 px-3 text-slate-700 font-semibold">{w.total_weight_kg} kg</td>
                    <td className="py-3 px-3">
                      <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-bold ${
                        w.is_available
                          ? 'bg-emerald-100 text-emerald-800'
                          : 'bg-amber-100 text-amber-800'
                      }`}>
                        {w.is_available ? 'Available' : 'On Route / Off'}
                      </span>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="6" className="py-8 text-center text-slate-400">
                    No worker performance records found for this timeframe.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

