import React, { useCallback, useEffect, useState } from 'react';
import { Plus, RefreshCw, Search, Users } from 'lucide-react';
import operationsService from '../../services/operationsService';
import { Button } from '../../components/ui/Button';
import { EmptyState } from '../../components/ui/EmptyState';
import { Skeleton } from '../../components/ui/Skeleton';
import { useToast } from '../../components/ui/Toast';

const emptyWorker = {
  full_name: '',
  email: '',
  phone: '',
  password: '',
  department: '',
  designation: '',
  joining_date: '',
};

const fieldClass = 'w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-800 outline-none focus:border-emerald-500';

export default function WorkerManagement() {
  const [result, setResult] = useState({ workers: [], total: 0 });
  const [unprofiled, setUnprofiled] = useState([]);
  const [form, setForm] = useState(emptyWorker);
  const [editing, setEditing] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const { toast } = useToast();

  const loadWorkers = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [workers, existingAccounts] = await Promise.all([
        operationsService.getWorkers({ search, per_page: 100 }),
        operationsService.getUnprofiledWorkers(),
      ]);
      setResult(workers);
      setUnprofiled(existingAccounts || []);
    } catch (requestError) {
      const message = requestError.response?.data?.message || 'Workers could not be loaded.';
      setError(message);
      toast({ type: 'danger', title: 'Workers unavailable', message });
    } finally {
      setLoading(false);
    }
  }, [search]);

  useEffect(() => {
    loadWorkers();
  }, [loadWorkers]);

  const openNew = () => {
    setEditing(null);
    setForm(emptyWorker);
    setShowForm(true);
    setMessage('');
  };

  const openEdit = (worker) => {
    setEditing(worker);
    setForm({
      full_name: worker.user?.full_name || '',
      email: worker.user?.email || '',
      phone: worker.user?.phone || '',
      password: '',
      department: worker.department || '',
      designation: worker.designation || '',
      joining_date: worker.joining_date || '',
    });
    setShowForm(true);
    setMessage('');
  };

  const submit = async (event) => {
    event.preventDefault();
    setSaving(true);
    setError('');
    try {
      if (editing) {
        const { password, ...payload } = form;
        await operationsService.updateWorker(editing.id, payload);
        setMessage('Worker details updated.');
        toast({ type: 'success', title: 'Worker updated' });
      } else {
        await operationsService.createWorker(form);
        setMessage('Worker account created.');
        toast({ type: 'success', title: 'Worker created' });
      }
      setShowForm(false);
      setForm(emptyWorker);
      await loadWorkers();
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Worker could not be saved.');
    } finally {
      setSaving(false);
    }
  };

  const changeStatus = async (worker, availability_status) => {
    setError('');
    try {
      await operationsService.updateWorkerStatus(worker.id, availability_status);
      await loadWorkers();
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Worker status could not be updated.');
    }
  };

  const createProfile = async (user) => {
    setError('');
    try {
      await operationsService.createExistingWorkerProfile(user.id);
      setMessage(`Worker profile created for ${user.full_name}.`);
      await loadWorkers();
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Worker profile could not be created.');
    }
  };

  return (
    <div className="space-y-5">
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-emerald-800">People and permissions</p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-slate-900">Worker management</h1>
          <p className="mt-1 text-sm text-slate-500">Create worker accounts and manage availability for collection assignments.</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" onClick={loadWorkers} loading={loading}>
            <RefreshCw className={`h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} /> Refresh
          </Button>
          <button type="button" onClick={openNew} className="inline-flex items-center gap-2 rounded-lg bg-emerald-700 px-3 py-2 text-xs font-semibold text-white hover:bg-emerald-800">
            <Plus className="h-4 w-4" /> Add worker
          </button>
        </div>
      </header>

      {message && <div role="status" className="rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800">{message}</div>}
      {error && <div role="alert" className="rounded-lg border border-danger-200 bg-danger-50 px-4 py-3 text-sm text-danger-700"><div>{error}</div><Button variant="outline" size="sm" onClick={loadWorkers} className="mt-3">Retry</Button></div>}
      {loading && result.workers.length === 0 && <Skeleton className="h-72" />}
      {!loading && !error && result.workers.length === 0 && <EmptyState title="No workers found" description="Add a worker or provision an existing account." />}

      {showForm && (
        <form onSubmit={submit} className="grid gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-sm sm:grid-cols-2 lg:grid-cols-3">
          <h2 className="text-sm font-bold text-slate-900 sm:col-span-2 lg:col-span-3">{editing ? 'Edit worker' : 'Create worker account'}</h2>
          <input aria-label="Worker full name" required className={fieldClass} placeholder="Full name" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
          <input aria-label="Worker email" required type="email" className={fieldClass} placeholder="Email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          <input aria-label="Worker phone" className={fieldClass} placeholder="Phone" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
          {!editing && <input aria-label="Initial worker password" required minLength={8} type="password" className={fieldClass} placeholder="Initial password (8+ characters)" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />}
          <input aria-label="Worker department" className={fieldClass} placeholder="Department" value={form.department} onChange={(e) => setForm({ ...form, department: e.target.value })} />
          <input aria-label="Worker designation" className={fieldClass} placeholder="Designation" value={form.designation} onChange={(e) => setForm({ ...form, designation: e.target.value })} />
          <label className="text-xs text-slate-500">Joining date<input aria-label="Worker joining date" type="date" className={`${fieldClass} mt-1`} value={form.joining_date} onChange={(e) => setForm({ ...form, joining_date: e.target.value })} /></label>
          <div className="flex items-center gap-2 sm:col-span-2 lg:col-span-3">
            <button disabled={saving} className="rounded-lg bg-emerald-700 px-4 py-2 text-xs font-semibold text-white disabled:opacity-50">{saving ? 'Saving…' : 'Save worker'}</button>
            <button type="button" onClick={() => setShowForm(false)} className="rounded-lg border border-slate-200 px-4 py-2 text-xs font-semibold text-slate-700">Cancel</button>
          </div>
        </form>
      )}

      {unprofiled.length > 0 && (
        <section className="rounded-xl border border-amber-200 bg-amber-50 p-4">
          <h2 className="text-sm font-bold text-amber-900">Existing worker accounts need profiles</h2>
          <p className="mt-1 text-xs text-amber-800">These legacy accounts are retained. Create a Phase 6 profile before they use worker features.</p>
          <div className="mt-3 space-y-2">
            {unprofiled.map((user) => <div key={user.id} className="flex flex-wrap items-center justify-between gap-2 rounded-lg bg-white px-3 py-2 text-xs"><span className="text-slate-700">{user.full_name} · {user.email}</span><button type="button" onClick={() => createProfile(user)} className="font-semibold text-emerald-800 hover:underline">Create worker profile</button></div>)}
          </div>
        </section>
      )}

      <section className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 px-4 py-3">
          <div className="flex items-center gap-2 text-xs text-slate-500"><Users className="h-4 w-4" /> {result.total} workers</div>
          <label className="relative">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
            <input aria-label="Search workers" className={`${fieldClass} pl-9 sm:w-72`} placeholder="Name, email, employee code" value={search} onChange={(e) => setSearch(e.target.value)} />
          </label>
        </div>
        {loading ? <div className="p-10 text-center text-sm text-slate-500">Loading workers…</div> : result.workers.length === 0 ? (
          <div className="p-10 text-center text-sm text-slate-500">No worker profiles found.</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[760px] text-left text-xs">
              <thead className="bg-slate-50 text-[10px] uppercase tracking-wide text-slate-500"><tr><th className="px-4 py-3">Worker</th><th className="px-4 py-3">Employee code</th><th className="px-4 py-3">Department</th><th className="px-4 py-3">Active tasks</th><th className="px-4 py-3">Availability</th><th className="px-4 py-3">Actions</th></tr></thead>
              <tbody className="divide-y divide-slate-100">
                {result.workers.map((worker) => (
                  <tr key={worker.id}>
                    <td className="px-4 py-3"><div className="font-semibold text-slate-900">{worker.user?.full_name}</div><div className="text-slate-500">{worker.user?.email}</div></td>
                    <td className="px-4 py-3 font-mono text-slate-600">{worker.employee_code}</td>
                    <td className="px-4 py-3 text-slate-600">{worker.department || '—'}{worker.designation ? ` · ${worker.designation}` : ''}</td>
                    <td className="px-4 py-3 text-slate-600">{worker.active_assignments}</td>
                    <td className="px-4 py-3">
                      {['Assigned', 'On Duty'].includes(worker.availability_status) ? (
                        <span className="rounded-md bg-slate-100 px-2 py-1 text-slate-700">{worker.availability_status}</span>
                      ) : (
                        <select aria-label={`Availability for ${worker.user?.full_name}`} value={worker.availability_status} onChange={(e) => changeStatus(worker, e.target.value)} className="rounded-md border border-slate-200 bg-white px-2 py-1">
                          {['Available', 'On Leave', 'Inactive'].map((status) => <option key={status}>{status}</option>)}
                        </select>
                      )}
                    </td>
                    <td className="px-4 py-3"><button type="button" onClick={() => openEdit(worker)} className="font-semibold text-emerald-800 hover:underline">Edit</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
