import React, { useEffect, useMemo, useState } from 'react';
import {
  AlertCircle,
  CheckCircle2,
  LoaderCircle,
  MapPin,
  QrCode,
  RefreshCw,
  Truck,
} from 'lucide-react';
import workerService from '../../services/workerService';
import { Button } from '../../components/ui/Button';
import { EmptyState } from '../../components/ui/EmptyState';
import { Input } from '../../components/ui/Input';
import { Skeleton } from '../../components/ui/Skeleton';
import ThemeToggle from '../../components/ui/ThemeToggle';
import { useToast } from '../../components/ui/Toast';

export default function WorkerPortal({ user, theme, onToggleTheme }) {
  const [assignments, setAssignments] = useState([]);
  const [route, setRoute] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [selectedAssignmentId, setSelectedAssignmentId] = useState('');
  const [qrCode, setQrCode] = useState('');
  const [verifying, setVerifying] = useState(false);
  const [qrError, setQrError] = useState('');
  const { toast } = useToast();

  const load = async () => {
    setLoading(true);
    setError('');
    try {
      const [assignmentList, currentRoute] = await Promise.all([
        workerService.getAssignments(),
        workerService.getCurrentRoute(),
      ]);
      setAssignments(Array.isArray(assignmentList) ? assignmentList : []);
      setRoute(currentRoute);
      setSelectedAssignmentId((current) => current || assignmentList?.[0]?.id || '');
    } catch (requestError) {
      const message = requestError.response?.data?.message || requestError.message || 'Unable to load worker assignments.';
      setError(message);
      toast({ type: 'danger', title: 'Assignments unavailable', message });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const activeAssignment = useMemo(
    () => assignments.find((item) => String(item.id) === String(selectedAssignmentId)),
    [assignments, selectedAssignmentId],
  );

  const transition = async (action) => {
    if (!activeAssignment) return;
    setError('');
    setNotice('');
    try {
      if (action === 'accept') {
        await workerService.acceptAssignment(activeAssignment.id);
      } else {
        await workerService.startAssignment(activeAssignment.id);
      }
      setNotice(action === 'accept' ? 'Assignment accepted.' : 'Collection started.');
      toast({ type: 'success', title: action === 'accept' ? 'Assignment accepted' : 'Collection started' });
      await load();
    } catch (requestError) {
      setError(requestError.response?.data?.message || requestError.message || 'Assignment update failed.');
    }
  };

  const verifyQr = async (event) => {
    event.preventDefault();
    if (!activeAssignment || !qrCode.trim()) return;
    if (!qrCode.trim()) {
      setQrError('Enter the QR code shown on the bin.');
      return;
    }
    setVerifying(true);
    setError('');
    setNotice('');
    try {
      const result = await workerService.verifyQr({
        assignment_id: activeAssignment.id,
        qr_code: qrCode.trim(),
      });
      setNotice(result.message || 'QR code verified.');
      toast({ type: 'success', title: 'QR code verified' });
      setQrCode('');
    } catch (requestError) {
      setError(requestError.response?.data?.message || requestError.message || 'QR verification failed.');
    } finally {
      setVerifying(false);
    }
  };

  const completed = assignments.filter((item) => item.assignment_status === 'Completed').length;

  return (
    <div className="worker-portal min-h-screen bg-slate-950 px-4 py-6 text-slate-100">
      <div className="mx-auto max-w-5xl space-y-5">
        <header className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 pb-4">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-emerald-400">Field worker console</p>
            <h1 className="mt-1 text-2xl font-bold text-white">{user?.full_name || 'Worker'}</h1>
          </div>
          <div className="flex items-center gap-2">
            <ThemeToggle theme={theme} onToggle={onToggleTheme} />
            <Button variant="outline" size="sm" onClick={load} loading={loading} className="border-slate-700 text-slate-200">
              <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} /> Refresh
            </Button>
          </div>
        </header>

        {error && <div role="alert" className="rounded-lg border border-danger-500/40 bg-danger-950/50 p-4 text-sm text-danger-200"><div className="flex items-center gap-2"><AlertCircle className="h-4 w-4" />{error}</div><Button variant="outline" size="sm" onClick={load} className="mt-3 border-danger-500/40 text-danger-200">Retry</Button></div>}
        {notice && <div role="status" className="flex items-center gap-2 rounded-lg border border-emerald-500/40 bg-emerald-950/50 p-4 text-sm text-emerald-200"><CheckCircle2 className="h-4 w-4" />{notice}</div>}

        {loading && assignments.length === 0 ? (
          <Skeleton className="h-72" />
        ) : assignments.length === 0 ? (
          <EmptyState title="No assignments available" description="New assignments will appear here when they are dispatched." />
        ) : (
          <div className="grid gap-5 lg:grid-cols-[1fr_2fr]">
            <section className="space-y-3 rounded-xl border border-slate-800 bg-slate-900 p-4">
              <h2 className="text-sm font-bold text-white">Assignments ({completed} completed)</h2>
              {assignments.map((assignment) => (
                <button
                  type="button"
                  key={assignment.id}
                  onClick={() => setSelectedAssignmentId(String(assignment.id))}
                  className={`w-full rounded-lg border p-3 text-left ${String(selectedAssignmentId) === String(assignment.id) ? 'border-emerald-500 bg-emerald-950/40' : 'border-slate-800 bg-slate-950'}`}
                >
                  <span className="block text-xs font-semibold text-white">{assignment.collection_request?.task_code || `Assignment ${assignment.id}`}</span>
                  <span className="mt-1 block text-[11px] text-slate-400">{assignment.assignment_status} · {assignment.vehicle_registration || 'No vehicle'}</span>
                </button>
              ))}
            </section>

            {activeAssignment && (
              <section className="space-y-4 rounded-xl border border-slate-800 bg-slate-900 p-5">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <h2 className="text-lg font-bold text-white">{activeAssignment.collection_request?.report_title || 'Collection assignment'}</h2>
                    <p className="mt-1 text-xs text-slate-400">{activeAssignment.collection_request?.address || 'No address provided'}</p>
                  </div>
                  <span className="rounded-full border border-slate-700 px-2 py-1 text-[10px] font-semibold text-slate-300">{activeAssignment.assignment_status}</span>
                </div>

                <div className="grid gap-3 sm:grid-cols-2 text-xs">
                  <div className="rounded-lg bg-slate-950 p-3"><span className="text-slate-500">Vehicle</span><p className="mt-1 font-semibold text-white">{activeAssignment.vehicle_registration || 'Unassigned'}</p></div>
                  <div className="rounded-lg bg-slate-950 p-3"><span className="text-slate-500">Waste category</span><p className="mt-1 font-semibold text-white">{activeAssignment.collection_request?.waste_category || 'Unknown'}</p></div>
                  <div className="rounded-lg bg-slate-950 p-3"><span className="text-slate-500">Estimated quantity</span><p className="mt-1 font-semibold text-white">{activeAssignment.collection_request?.estimated_waste_quantity ?? '—'} {activeAssignment.collection_request?.quantity_unit || ''}</p></div>
                  <div className="rounded-lg bg-slate-950 p-3"><span className="text-slate-500">Priority</span><p className="mt-1 font-semibold text-white">{activeAssignment.collection_request?.priority || 'Normal'}</p></div>
                </div>

                {activeAssignment.assignment_status === 'Assigned' && (
                  <button type="button" onClick={() => transition('accept')} className="rounded-lg bg-emerald-600 px-4 py-2 text-xs font-bold text-white">Accept assignment</button>
                )}
                {activeAssignment.assignment_status === 'Accepted' && (
                  <button type="button" onClick={() => transition('start')} className="rounded-lg bg-blue-600 px-4 py-2 text-xs font-bold text-white">Start collection</button>
                )}

                {activeAssignment.assignment_status === 'In Progress' && (
                  <form onSubmit={verifyQr} className="space-y-2 border-t border-slate-800 pt-4">
                    <label htmlFor="qr-code" className="block text-xs font-semibold text-slate-300">Bin QR code</label>
                    <div className="flex gap-2">
                      <Input id="qr-code" value={qrCode} onChange={(event) => { setQrCode(event.target.value); setQrError(''); }} error={qrError} placeholder="Enter the code shown on the bin" className="border-slate-700 bg-slate-950 text-white" />
                      <Button type="submit" loading={verifying} disabled={!qrCode.trim()}><QrCode className="h-4 w-4" />Verify</Button>
                    </div>
                  </form>
                )}

                {route && (
                  <div className="border-t border-slate-800 pt-4 text-xs text-slate-400">
                    <div className="flex items-center gap-2"><Truck className="h-4 w-4 text-emerald-400" /><span>{route.route_code} · {route.total_distance_km} km · {route.stops?.length || 0} stops</span></div>
                    {route.stops?.[0] && <div className="mt-2 flex items-start gap-2"><MapPin className="h-4 w-4 shrink-0 text-slate-500" /><span>{route.stops[0].report_title || route.stops[0].address}</span></div>}
                  </div>
                )}
              </section>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
