import React, { useEffect, useState } from 'react';
import {
  ArrowLeft,
  Check,
  Clock3,
  LoaderCircle,
  MapPin,
  X,
} from 'lucide-react';
import adminService from '../../services/adminService';
import ReportStatusBadge from '../../components/admin/ReportStatusBadge';
import { Button } from '../../components/ui/Button';
import { EmptyState } from '../../components/ui/EmptyState';
import { Skeleton } from '../../components/ui/Skeleton';
import { useToast } from '../../components/ui/Toast';

const transitions = {
  Pending: [{ status: 'Under Review', label: 'Start review', style: 'bg-blue-700 hover:bg-blue-800' }],
  Approved: [{ status: 'Assigned', label: 'Mark assigned', style: 'bg-violet-700 hover:bg-violet-800' }],
  Assigned: [{ status: 'Collected', label: 'Mark collected', style: 'bg-teal-700 hover:bg-teal-800' }],
  Collected: [{ status: 'Resolved', label: 'Resolve report', style: 'bg-slate-700 hover:bg-slate-800' }],
};

function formatDate(value) {
  return value ? new Date(value).toLocaleString() : '—';
}

export default function ReportDetails({ reportId, onBack, onUpdated, onNavigate }) {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [rejecting, setRejecting] = useState(false);
  const [reason, setReason] = useState('');
  const [error, setError] = useState('');
  const { toast } = useToast();

  const loadReport = async () => {
    setLoading(true);
    setError('');
    try {
      setReport(await adminService.getReport(reportId));
    } catch (requestError) {
      const message = requestError.response?.data?.message || 'Report details could not be loaded.';
      setError(message);
      toast({ type: 'danger', title: 'Report unavailable', message });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadReport();
  }, [reportId]);

  const updateStatus = async (status, rejectionReason) => {
    setSaving(true);
    setError('');
    try {
      if (status === 'Approved') {
        await adminService.approveReport(reportId);
      } else if (status === 'Rejected') {
        await adminService.rejectReport(reportId, rejectionReason);
      } else {
        await adminService.updateReportStatus(reportId, status);
      }
      setRejecting(false);
      setReason('');
      await loadReport();
      onUpdated?.();
      toast({ type: 'success', title: 'Report status updated' });
    } catch (requestError) {
      const message = requestError.response?.data?.message || 'The report status could not be updated.';
      setError(message);
      toast({ type: 'danger', title: 'Update failed', message });
    } finally {
      setSaving(false);
    }
  };

  if (loading && !report) {
    return <Skeleton className="h-96" />;
  }
  if (!report) {
    return (
      <div className="space-y-4">
        <button type="button" onClick={onBack} className="inline-flex items-center gap-2 text-sm font-semibold text-slate-600 hover:text-emerald-800"><ArrowLeft className="h-4 w-4" /> Back to reports</button>
        {error ? <div role="alert" className="rounded-lg border border-danger-200 bg-danger-50 px-4 py-3 text-sm text-danger-700"><div>{error}</div><Button variant="outline" size="sm" onClick={loadReport} className="mt-3">Retry</Button></div> : <EmptyState title="Report unavailable" description="The selected report could not be loaded." />}
      </div>
    );
  }

  const actions = [
    ...(report.status === 'Pending' || report.status === 'Under Review'
      ? [{ status: 'Approved', label: 'Approve report', icon: Check, style: 'bg-emerald-700 hover:bg-emerald-800' }]
      : []),
    ...(report.status === 'Pending' || report.status === 'Under Review'
      ? [{ status: 'Rejected', label: 'Reject report', icon: X, style: 'bg-rose-700 hover:bg-rose-800' }]
      : []),
    ...(transitions[report.status] || []).map((action) => ({ ...action, icon: Clock3 })),
  ];

  return (
    <div className="space-y-5">
      <button type="button" onClick={onBack} className="inline-flex items-center gap-2 text-sm font-semibold text-slate-600 hover:text-emerald-800"><ArrowLeft className="h-4 w-4" /> Back to reports</button>
      {error && <div role="alert" className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">{error}</div>}

      <header className="flex flex-wrap items-start justify-between gap-3 rounded-xl border border-slate-200 bg-white p-5">
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-xl font-bold text-slate-900">{report.title}</h1>
            <ReportStatusBadge status={report.status} />
          </div>
          <p className="mt-1 font-mono text-xs text-slate-500">{report.report_code}</p>
          <p className="mt-2 text-xs text-slate-500">Submitted {formatDate(report.created_at)}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          {actions.map(({ status, label, icon: Icon, style }) => (
            <button key={status} type="button" disabled={saving} onClick={() => status === 'Rejected' ? setRejecting(true) : updateStatus(status)} className={`inline-flex items-center gap-2 rounded-lg px-3 py-2 text-xs font-semibold text-white disabled:opacity-50 ${style}`}>
              {saving ? <LoaderCircle className="h-4 w-4 animate-spin" /> : <Icon className="h-4 w-4" />}{label}
            </button>
          ))}
        </div>
      </header>

      {rejecting && (
        <section className="rounded-xl border border-rose-200 bg-rose-50 p-4">
          <label htmlFor="rejection-reason" className="block text-xs font-semibold text-rose-900">Reason for rejection (required)</label>
          <textarea id="rejection-reason" maxLength={2000} value={reason} onChange={(event) => setReason(event.target.value)} rows={3} className="mt-2 w-full rounded-lg border border-rose-200 bg-white p-3 text-sm outline-none focus:border-rose-500" />
          <div className="mt-2 flex justify-end gap-2">
            <button type="button" onClick={() => setRejecting(false)} className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700">Cancel</button>
            <button type="button" disabled={saving || !reason.trim()} onClick={() => updateStatus('Rejected', reason)} className="rounded-lg bg-rose-700 px-3 py-2 text-xs font-semibold text-white disabled:opacity-50">Confirm rejection</button>
          </div>
        </section>
      )}

      <div className="grid grid-cols-1 gap-4 xl:grid-cols-[1.4fr_1fr]">
        <section className="space-y-4 rounded-xl border border-slate-200 bg-white p-5">
          <div>
            <h2 className="text-sm font-bold text-slate-900">Report information</h2>
            <p className="mt-3 whitespace-pre-wrap text-sm leading-6 text-slate-700">{report.description || 'No description provided.'}</p>
          </div>
          <dl className="grid grid-cols-2 gap-3 border-t border-slate-100 pt-4 text-xs sm:grid-cols-3">
            <div><dt className="text-slate-500">Waste category</dt><dd className="mt-1 font-semibold text-slate-800">{report.waste_category}</dd></div>
            <div><dt className="text-slate-500">Priority</dt><dd className="mt-1 font-semibold capitalize text-slate-800">{report.priority}</dd></div>
            <div><dt className="text-slate-500">AI category</dt><dd className="mt-1 font-semibold text-slate-800">{report.ai_predicted_category || '—'}</dd></div>
            <div className="col-span-2 sm:col-span-3">
              <dt className="flex items-center gap-1 text-slate-500"><MapPin className="h-3 w-3" /> Location</dt>
              <dd className="mt-1 font-semibold text-slate-800">{report.address || 'Address unavailable'}{report.latitude != null && report.longitude != null ? ` (${Number(report.latitude).toFixed(5)}, ${Number(report.longitude).toFixed(5)})` : ''}</dd>
              {report.latitude != null && report.longitude != null && <button type="button" onClick={() => onNavigate?.('map')} className="mt-1 text-[10px] font-semibold text-emerald-800 hover:underline">Open report map</button>}
            </div>
          </dl>
          {report.rejection_reason && <div className="rounded-lg border border-rose-100 bg-rose-50 p-3 text-xs text-rose-800"><strong>Rejection reason:</strong> {report.rejection_reason}</div>}
          {report.media?.length > 0 && (
            <div className="border-t border-slate-100 pt-4">
              <h3 className="mb-2 text-xs font-bold text-slate-900">Attached media</h3>
              <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
                {report.media.map((media) => (
                  <a key={media.id || media.file_url} href={media.file_url || media.url} target="_blank" rel="noreferrer" className="block overflow-hidden rounded-lg border border-slate-200">
                    <img src={media.file_url || media.url} alt={media.filename || 'Waste report attachment'} className="h-36 w-full object-cover" />
                  </a>
                ))}
              </div>
            </div>
          )}
        </section>

        <div className="space-y-4">
          <section className="rounded-xl border border-slate-200 bg-white p-5">
            <h2 className="text-sm font-bold text-slate-900">Resident</h2>
            <p className="mt-3 text-sm font-semibold text-slate-800">{report.resident?.full_name || report.resident_name || 'Unknown resident'}</p>
            {report.resident?.email && <p className="mt-1 text-xs text-slate-600">{report.resident.email}</p>}
            {report.resident?.phone && <p className="mt-1 text-xs text-slate-600">{report.resident.phone}</p>}
            <p className="mt-3 text-[10px] text-slate-500">Last updated {formatDate(report.updated_at)}</p>
          </section>
          <section className="rounded-xl border border-slate-200 bg-white p-5">
            <h2 className="text-sm font-bold text-slate-900">Report activity</h2>
            {report.activity?.length ? (
              <ol className="mt-4 space-y-4">
                {report.activity.map((event) => (
                  <li key={event.id} className="relative border-l border-slate-200 pb-1 pl-4 last:border-transparent">
                    <span className="absolute -left-1 top-1 h-2 w-2 rounded-full bg-emerald-600" />
                    <p className="text-xs font-semibold text-slate-800">{event.action}</p>
                    <p className="mt-1 text-[10px] text-slate-500">{event.actor || 'System'} · {formatDate(event.created_at)}</p>
                    {event.reason && <p className="mt-1 text-[10px] text-slate-600">{event.reason}</p>}
                  </li>
                ))}
              </ol>
            ) : <p className="mt-3 text-xs text-slate-500">No review activity recorded.</p>}
          </section>
        </div>
      </div>
    </div>
  );
}
