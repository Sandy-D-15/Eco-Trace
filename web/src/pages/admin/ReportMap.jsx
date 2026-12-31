import React, { useEffect, useState } from 'react';
import { CircleMarker, MapContainer, Popup, TileLayer, useMap } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import { LoaderCircle, MapPin, RefreshCw } from 'lucide-react';
import ReportStatusBadge from '../../components/admin/ReportStatusBadge';
import adminService from '../../services/adminService';
import { Button } from '../../components/ui/Button';
import { EmptyState } from '../../components/ui/EmptyState';
import { Skeleton } from '../../components/ui/Skeleton';
import { useToast } from '../../components/ui/Toast';
import { colors } from '../../theme/colors';

function FitReports({ reports }) {
  const map = useMap();
  useEffect(() => {
    const points = reports
      .filter((report) => Number.isFinite(Number(report.latitude)) && Number.isFinite(Number(report.longitude)))
      .map((report) => [Number(report.latitude), Number(report.longitude)]);
    if (points.length === 1) map.setView(points[0], 14);
    else if (points.length > 1) map.fitBounds(points, { padding: [28, 28], maxZoom: 14 });
  }, [map, reports]);
  return null;
}

export default function ReportMap({ onViewReport }) {
  const [reports, setReports] = useState([]);
  const [categories, setCategories] = useState([]);
  const [category, setCategory] = useState('all');
  const [status, setStatus] = useState('all');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [total, setTotal] = useState(0);
  const [truncated, setTruncated] = useState(false);
  const { toast } = useToast();

  const load = async () => {
    setLoading(true);
    setError('');
    try {
      const [result, categoryList] = await Promise.all([
        adminService.getMapReports({ category, status, limit: 1000 }),
        adminService.getWasteCategories(),
      ]);
      setReports(result.reports || []);
      setTotal(result.total || 0);
      setTruncated(Boolean(result.truncated));
      setCategories(categoryList || []);
    } catch (requestError) {
      const message = requestError.response?.data?.message || 'Map reports could not be loaded.';
      setError(message);
      toast({ type: 'danger', title: 'Map unavailable', message });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [category, status]);

  return (
    <div className="space-y-5">
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-emerald-800">Geographic view</p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-slate-900">Report locations</h1>
          <p className="mt-1 text-sm text-slate-500">Reports with valid coordinates. Select a marker to open its details.</p>
        </div>
        <Button variant="outline" size="sm" onClick={load} loading={loading}><RefreshCw className="h-3.5 w-3.5" />Refresh</Button>
      </header>

      <section className="flex flex-wrap items-center gap-3 rounded-xl border border-slate-200 bg-white p-4">
        <label className="text-xs text-slate-500">Category
          <select aria-label="Filter report map category" value={category} onChange={(event) => setCategory(event.target.value)} className="ml-2 rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs text-slate-700">
            <option value="all">All categories</option>
            {categories.map((item) => <option key={item} value={item}>{item}</option>)}
          </select>
        </label>
        <label className="text-xs text-slate-500">Status
          <select aria-label="Filter report map status" value={status} onChange={(event) => setStatus(event.target.value)} className="ml-2 rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs text-slate-700">
            <option value="all">All statuses</option>
            {['Pending', 'Under Review', 'Approved', 'Rejected', 'Assigned', 'Collected', 'Resolved'].map((item) => <option key={item}>{item}</option>)}
          </select>
        </label>
        <span className="ml-auto text-xs text-slate-500">{reports.length} of {total} mapped report{total === 1 ? '' : 's'}</span>
      </section>

      {error && <div role="alert" className="rounded-lg border border-danger-200 bg-danger-50 px-4 py-3 text-sm text-danger-700"><div>{error}</div><Button variant="outline" size="sm" onClick={load} className="mt-3">Retry</Button></div>}
      <section className="relative h-[60vh] min-h-[380px] overflow-hidden rounded-xl border border-slate-200 bg-slate-100 shadow-sm">
        {loading && (
          <div className="absolute inset-0 z-[1000] p-6"><Skeleton className="h-full" /></div>
        )}
        <MapContainer center={[19.076, 72.8777]} zoom={11} scrollWheelZoom className="h-full w-full">
          <TileLayer attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
          <FitReports reports={reports} />
          {reports.map((report) => (
            <CircleMarker key={report.id} center={[Number(report.latitude), Number(report.longitude)]} radius={8} pathOptions={{ color: colors.primaryDark, fillColor: colors.primaryLight, fillOpacity: 0.8, weight: 2 }}>
              <Popup>
                <div className="min-w-48 space-y-2">
                  <div className="font-mono text-[10px] text-slate-500">{report.report_code}</div>
                  <div className="font-semibold text-slate-900">{report.title}</div>
                  <div className="text-xs text-slate-600">{report.waste_category} · {report.priority} priority</div>
                  <ReportStatusBadge status={report.status} />
                  <button type="button" onClick={() => onViewReport(report.id)} className="block text-xs font-semibold text-emerald-800 hover:underline">Open report details</button>
                </div>
              </Popup>
            </CircleMarker>
          ))}
        </MapContainer>
      </section>
      {!loading && !reports.length && !error && (
        <EmptyState icon={MapPin} title="No mapped reports" description="No reports with coordinates match these filters." />
      )}
      {truncated && <p className="text-xs text-amber-800">Showing the newest 1,000 reports. Narrow the filters to view a smaller set.</p>}
    </div>
  );
}
