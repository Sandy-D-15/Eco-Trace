import React, { useCallback, useEffect, useState } from 'react';
import { ClipboardList, Plus, RefreshCw } from 'lucide-react';
import operationsService from '../../services/operationsService';
import { Button } from '../../components/ui/Button';
import { EmptyState } from '../../components/ui/EmptyState';
import { Skeleton } from '../../components/ui/Skeleton';
import { useToast } from '../../components/ui/Toast';

const fieldClass = 'rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-800 outline-none focus:border-emerald-500';

export default function CollectionManagement() {
  const [requests, setRequests] = useState([]);
  const [assignments, setAssignments] = useState([]);
  const [reports, setReports] = useState([]);
  const [workers, setWorkers] = useState([]);
  const [vehicles, setVehicles] = useState([]);
  const [activeTab, setActiveTab] = useState('requests');
  const [showCreate, setShowCreate] = useState(false);
  const [assigning, setAssigning] = useState(null);
  const [schedule, setSchedule] = useState(null);
  const [form, setForm] = useState({ report_id: '', priority: 'Normal', estimated_waste_quantity: '', quantity_unit: 'kg', scheduled_date: '', scheduled_time: '' });
  const [assignmentForm, setAssignmentForm] = useState({ worker_id: '', vehicle_id: '', admin_notes: '', reason: '' });
  const [scheduleForm, setScheduleForm] = useState({ scheduled_date: '', scheduled_time: '' });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const { toast } = useToast();

  const loadData = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [collectionData, assignmentData] = await Promise.all([
        operationsService.getCollections({ per_page: 100 }),
        operationsService.getAssignments(),
      ]);
      setRequests(collectionData.requests || []);
      setAssignments(assignmentData || []);
    } catch (requestError) {
      const message = requestError.response?.data?.message || 'Collection operations could not be loaded.';
      setError(message);
      toast({ type: 'danger', title: 'Collection data unavailable', message });
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const openCreate = async () => {
    setError('');
    try {
      setReports(await operationsService.getAvailableReports());
      setForm({ report_id: '', priority: 'Normal', estimated_waste_quantity: '', quantity_unit: 'kg', scheduled_date: '', scheduled_time: '' });
      setShowCreate(true);
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Approved reports could not be loaded.');
    }
  };

  const createRequest = async (event) => {
    event.preventDefault();
    setError('');
    try {
      const payload = { ...form, report_id: Number(form.report_id) };
      if (!payload.estimated_waste_quantity) {
        delete payload.estimated_waste_quantity;
        delete payload.quantity_unit;
      }
      if (!payload.scheduled_date) {
        delete payload.scheduled_date;
        delete payload.scheduled_time;
      }
      await operationsService.createCollection(payload);
      setShowCreate(false);
      setMessage('Collection request created.');
      toast({ type: 'success', title: 'Collection request created' });
      await loadData();
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Collection request could not be created.');
    }
  };

  const openAssignment = async (item) => {
    setError('');
    try {
      const [availableWorkers, availableVehicles] = await Promise.all([
        operationsService.getAvailableWorkers(),
        operationsService.getVehicles({ status: 'Available', per_page: 100 }),
      ]);
      setWorkers(availableWorkers || []);
      setVehicles(availableVehicles.vehicles || []);
      setAssignmentForm({ worker_id: '', vehicle_id: '', admin_notes: '', reason: '' });
      setAssigning(item);
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Available workers and vehicles could not be loaded.');
    }
  };

  const assignRequest = async (event) => {
    event.preventDefault();
    setError('');
    try {
      const payload = {
        ...assignmentForm,
        worker_id: Number(assignmentForm.worker_id),
        vehicle_id: Number(assignmentForm.vehicle_id),
      };
      if (assigning.active_assignment) {
        await operationsService.reassignCollection(assigning.active_assignment.id, payload);
      } else {
        await operationsService.assignCollection(assigning.id, payload);
      }
      setAssigning(null);
      setMessage('Collection assigned to worker and vehicle.');
      toast({ type: 'success', title: 'Collection assigned' });
      await loadData();
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Collection could not be assigned.');
    }
  };

  const openSchedule = (item) => {
    setSchedule(item);
    setScheduleForm({
      scheduled_date: item.scheduled_date || '',
      scheduled_time: item.scheduled_time || '',
    });
  };

  const saveSchedule = async (event) => {
    event.preventDefault();
    setError('');
    try {
      await operationsService.scheduleCollection(schedule.id, scheduleForm);
      setSchedule(null);
      setMessage('Collection schedule saved.');
      toast({ type: 'success', title: 'Schedule saved' });
      await loadData();
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Collection schedule could not be saved.');
    }
  };

  const cancelRequest = async (item) => {
    const reason = window.prompt(`Why are you cancelling ${item.request_code}?`);
    if (!reason?.trim()) return;
    setError('');
    try {
      await operationsService.cancelCollection(item.id, reason);
      setMessage('Collection request cancelled.');
      toast({ type: 'success', title: 'Collection cancelled' });
      await loadData();
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Collection request could not be cancelled.');
    }
  };

  const verifyEvidence = async (evidenceId, status) => {
    const reason = status === 'Rejected' ? window.prompt('Reason for rejecting this evidence?') : '';
    if (status === 'Rejected' && !reason?.trim()) return;
    setError('');
    try {
      await operationsService.verifyEvidence(evidenceId, status, reason);
      setMessage(`Evidence ${status.toLowerCase()}.`);
      toast({ type: 'success', title: 'Evidence updated' });
      await loadData();
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Evidence status could not be updated.');
    }
  };

  return (
    <div className="space-y-5">
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-emerald-800">Dispatch and collection workflow</p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-slate-900">Collection management</h1>
          <p className="mt-1 text-sm text-slate-500">Schedule approved reports, assign resources, and review collection evidence.</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" onClick={loadData} loading={loading}><RefreshCw className="h-3.5 w-3.5" />Refresh</Button>
          <button type="button" onClick={openCreate} className="inline-flex items-center gap-2 rounded-lg bg-emerald-700 px-3 py-2 text-xs font-semibold text-white"><Plus className="h-4 w-4" /> New collection</button>
        </div>
      </header>
      {message && <div role="status" className="rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800">{message}</div>}
      {error && <div role="alert" className="rounded-lg border border-danger-200 bg-danger-50 px-4 py-3 text-sm text-danger-700"><div>{error}</div><Button variant="outline" size="sm" onClick={loadData} className="mt-3">Retry</Button></div>}
      {loading && requests.length === 0 && <Skeleton className="h-80" />}
      {!loading && !error && requests.length === 0 && assignments.length === 0 && <EmptyState title="No collection work" description="Create a collection request to begin dispatch planning." />}

      {(showCreate || assigning || schedule) && (
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          {showCreate && (
            <form onSubmit={createRequest} className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              <h2 className="text-sm font-bold text-slate-900 sm:col-span-2 lg:col-span-3">Create collection request</h2>
              <select aria-label="Approved report for collection" required className={fieldClass} value={form.report_id} onChange={(e) => setForm({ ...form, report_id: e.target.value })}>
                <option value="">Select approved report</option>
                {reports.map((report) => <option key={report.id} value={report.id}>{report.report_code} — {report.title}</option>)}
              </select>
              <select aria-label="Collection priority" className={fieldClass} value={form.priority} onChange={(e) => setForm({ ...form, priority: e.target.value })}>{['Low', 'Normal', 'High', 'Urgent'].map((priority) => <option key={priority}>{priority}</option>)}</select>
              <input aria-label="Estimated quantity" type="number" min="0.01" step="0.01" className={fieldClass} placeholder="Estimated quantity" value={form.estimated_waste_quantity} onChange={(e) => setForm({ ...form, estimated_waste_quantity: e.target.value })} />
              <input aria-label="Quantity unit" className={fieldClass} placeholder="Unit (kg)" value={form.quantity_unit} onChange={(e) => setForm({ ...form, quantity_unit: e.target.value })} />
              <label className="text-xs text-slate-500">Schedule date<input aria-label="Collection schedule date" type="date" className={`${fieldClass} mt-1 w-full`} value={form.scheduled_date} onChange={(e) => setForm({ ...form, scheduled_date: e.target.value })} /></label>
              <label className="text-xs text-slate-500">Schedule time<input aria-label="Collection schedule time" type="time" className={`${fieldClass} mt-1 w-full`} value={form.scheduled_time} onChange={(e) => setForm({ ...form, scheduled_time: e.target.value })} /></label>
              <div className="flex gap-2 sm:col-span-2 lg:col-span-3"><button className="rounded-lg bg-emerald-700 px-4 py-2 text-xs font-semibold text-white">Create request</button><button type="button" onClick={() => setShowCreate(false)} className="rounded-lg border border-slate-200 px-4 py-2 text-xs font-semibold">Close</button></div>
            </form>
          )}
          {assigning && (
            <form onSubmit={assignRequest} className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              <h2 className="text-sm font-bold text-slate-900 sm:col-span-2 lg:col-span-3">Assign {assigning.request_code}</h2>
              <select aria-label="Assign collection worker" required className={fieldClass} value={assignmentForm.worker_id} onChange={(e) => setAssignmentForm({ ...assignmentForm, worker_id: e.target.value })}><option value="">Select available worker</option>{workers.map((worker) => <option key={worker.id} value={worker.id}>{worker.user?.full_name} · {worker.employee_code}</option>)}</select>
              <select aria-label="Assign collection vehicle" required className={fieldClass} value={assignmentForm.vehicle_id} onChange={(e) => setAssignmentForm({ ...assignmentForm, vehicle_id: e.target.value })}><option value="">Select available vehicle</option>{vehicles.map((vehicle) => <option key={vehicle.id} value={vehicle.id}>{vehicle.registration_number} · {vehicle.vehicle_type}</option>)}</select>
              <input aria-label="Assignment admin notes" className={fieldClass} placeholder="Admin notes" value={assignmentForm.admin_notes} onChange={(e) => setAssignmentForm({ ...assignmentForm, admin_notes: e.target.value })} />
              {assigning.active_assignment && <input aria-label="Reassignment reason" required className={fieldClass} placeholder="Reason for reassignment" value={assignmentForm.reason} onChange={(e) => setAssignmentForm({ ...assignmentForm, reason: e.target.value })} />}
              <div className="flex gap-2 sm:col-span-2 lg:col-span-3"><button className="rounded-lg bg-emerald-700 px-4 py-2 text-xs font-semibold text-white">Confirm assignment</button><button type="button" onClick={() => setAssigning(null)} className="rounded-lg border border-slate-200 px-4 py-2 text-xs font-semibold">Close</button></div>
            </form>
          )}
          {schedule && (
            <form onSubmit={saveSchedule} className="flex flex-wrap items-end gap-3">
              <h2 className="w-full text-sm font-bold text-slate-900">Schedule {schedule.request_code}</h2>
              <label className="text-xs text-slate-500">Date<input aria-label="Reschedule collection date" required type="date" className={`${fieldClass} mt-1 block`} value={scheduleForm.scheduled_date} onChange={(e) => setScheduleForm({ ...scheduleForm, scheduled_date: e.target.value })} /></label>
              <label className="text-xs text-slate-500">Time<input aria-label="Reschedule collection time" required type="time" className={`${fieldClass} mt-1 block`} value={scheduleForm.scheduled_time} onChange={(e) => setScheduleForm({ ...scheduleForm, scheduled_time: e.target.value })} /></label>
              <button className="rounded-lg bg-emerald-700 px-4 py-2 text-xs font-semibold text-white">Save schedule</button>
              <button type="button" onClick={() => setSchedule(null)} className="rounded-lg border border-slate-200 px-4 py-2 text-xs font-semibold">Close</button>
            </form>
          )}
        </div>
      )}

      <div className="flex gap-2 border-b border-slate-200">
        <button type="button" onClick={() => setActiveTab('requests')} className={`px-3 py-2 text-xs font-semibold ${activeTab === 'requests' ? 'border-b-2 border-emerald-700 text-emerald-800' : 'text-slate-500'}`}>Collection requests</button>
        <button type="button" onClick={() => setActiveTab('assignments')} className={`px-3 py-2 text-xs font-semibold ${activeTab === 'assignments' ? 'border-b-2 border-emerald-700 text-emerald-800' : 'text-slate-500'}`}>Assignment history</button>
      </div>

      <section className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        {loading ? <div className="p-10 text-center text-sm text-slate-500">Loading collection operations…</div> : activeTab === 'requests' ? requests.length === 0 ? (
          <div className="p-10 text-center text-sm text-slate-500"><ClipboardList className="mx-auto mb-2 h-5 w-5" />No collection requests yet.</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[960px] text-left text-xs">
              <thead className="bg-slate-50 text-[10px] uppercase tracking-wide text-slate-500"><tr><th className="px-4 py-3">Request</th><th className="px-4 py-3">Report</th><th className="px-4 py-3">Priority</th><th className="px-4 py-3">Schedule</th><th className="px-4 py-3">Worker / vehicle</th><th className="px-4 py-3">Status</th><th className="px-4 py-3">Actions</th></tr></thead>
              <tbody className="divide-y divide-slate-100">{requests.map((item) => {
                const activeAssignment = item.active_assignment;
                return <tr key={item.id}>
                  <td className="px-4 py-3 font-mono font-semibold text-slate-900">{item.request_code}</td>
                  <td className="px-4 py-3"><div className="font-medium text-slate-800">{item.report_code}</div><div className="text-slate-500">{item.report_title}</div></td>
                  <td className="px-4 py-3 text-slate-600">{item.priority}</td>
                  <td className="px-4 py-3 text-slate-600">{item.scheduled_at ? new Date(item.scheduled_at).toLocaleString() : 'Not scheduled'}</td>
                  <td className="px-4 py-3 text-slate-600">{activeAssignment ? `${activeAssignment.worker_name} · ${activeAssignment.vehicle_registration}` : 'Unassigned'}</td>
                  <td className="px-4 py-3"><span className="rounded-full bg-slate-100 px-2 py-1 text-[10px] font-semibold text-slate-700">{item.status}</span></td>
                  <td className="space-x-2 px-4 py-3">
                    {['Pending Assignment', 'Assigned', 'Accepted'].includes(item.status) && <><button type="button" onClick={() => openAssignment(item)} className="font-semibold text-emerald-800 hover:underline">{activeAssignment ? 'Reassign' : 'Assign'}</button>{item.status !== 'Accepted' && <button type="button" onClick={() => openSchedule(item)} className="font-semibold text-slate-700 hover:underline">Schedule</button>}<button type="button" onClick={() => cancelRequest(item)} className="font-semibold text-rose-700 hover:underline">Cancel</button></>}
                    {(item.evidence || []).map((evidence) => <span key={evidence.id} className="inline-flex items-center gap-1">{evidence.verification_status === 'Pending' && <><button type="button" onClick={() => verifyEvidence(evidence.id, 'Verified')} className="font-semibold text-emerald-800 hover:underline">Verify evidence</button><button type="button" onClick={() => verifyEvidence(evidence.id, 'Rejected')} className="font-semibold text-rose-700 hover:underline">Reject</button></>}</span>)}
                  </td>
                </tr>;
              })}</tbody>
            </table>
          </div>
        ) : assignments.length === 0 ? <div className="p-10 text-center text-sm text-slate-500">No assignment history yet.</div> : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[780px] text-left text-xs">
              <thead className="bg-slate-50 text-[10px] uppercase tracking-wide text-slate-500"><tr><th className="px-4 py-3">Collection</th><th className="px-4 py-3">Worker</th><th className="px-4 py-3">Vehicle</th><th className="px-4 py-3">Assigned</th><th className="px-4 py-3">Status</th><th className="px-4 py-3">Evidence</th></tr></thead>
              <tbody className="divide-y divide-slate-100">{assignments.map((item) => <tr key={item.id}><td className="px-4 py-3 font-mono text-slate-800">{item.collection_request?.request_code || item.collection_request?.task_code}</td><td className="px-4 py-3 text-slate-700">{item.worker_name} · {item.employee_code}</td><td className="px-4 py-3 text-slate-700">{item.vehicle_registration}</td><td className="px-4 py-3 text-slate-500">{item.assigned_at ? new Date(item.assigned_at).toLocaleString() : '—'}</td><td className="px-4 py-3">{item.assignment_status}</td><td className="px-4 py-3">{item.evidence ? `${item.evidence.verification_status} · ${item.evidence.collected_quantity} ${item.evidence.quantity_unit}` : '—'}</td></tr>)}</tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
