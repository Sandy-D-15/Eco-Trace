import React, { useCallback, useEffect, useState } from 'react';
import { CarFront, Plus, RefreshCw, Search } from 'lucide-react';
import operationsService from '../../services/operationsService';
import { Button } from '../../components/ui/Button';
import { EmptyState } from '../../components/ui/EmptyState';
import { Skeleton } from '../../components/ui/Skeleton';
import { useToast } from '../../components/ui/Toast';

const blankVehicle = {
  registration_number: '',
  vehicle_type: 'Garbage Truck',
  capacity_kg: '',
  capacity_unit: 'kg',
  fuel_type: '',
  notes: '',
};
const fieldClass = 'w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-800 outline-none focus:border-emerald-500';

export default function VehicleManagement() {
  const [result, setResult] = useState({ vehicles: [], total: 0 });
  const [form, setForm] = useState(blankVehicle);
  const [editing, setEditing] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const { toast } = useToast();

  const loadVehicles = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      setResult(await operationsService.getVehicles({ search, per_page: 100 }));
    } catch (requestError) {
      const message = requestError.response?.data?.message || 'Vehicles could not be loaded.';
      setError(message);
      toast({ type: 'danger', title: 'Vehicles unavailable', message });
    } finally {
      setLoading(false);
    }
  }, [search]);

  useEffect(() => {
    loadVehicles();
  }, [loadVehicles]);

  const openNew = () => {
    setEditing(null);
    setForm(blankVehicle);
    setShowForm(true);
  };

  const openEdit = (vehicle) => {
    setEditing(vehicle);
    setForm({
      registration_number: vehicle.registration_number,
      vehicle_type: vehicle.vehicle_type,
      capacity_kg: vehicle.capacity_kg ?? '',
      capacity_unit: vehicle.capacity_unit || 'kg',
      fuel_type: vehicle.fuel_type || '',
      notes: vehicle.notes || '',
    });
    setShowForm(true);
  };

  const submit = async (event) => {
    event.preventDefault();
    setSaving(true);
    setError('');
    try {
      if (editing) {
        await operationsService.updateVehicle(editing.id, form);
        setMessage('Vehicle updated.');
        toast({ type: 'success', title: 'Vehicle updated' });
      } else {
        await operationsService.createVehicle(form);
        setMessage('Vehicle added to the fleet.');
        toast({ type: 'success', title: 'Vehicle added' });
      }
      setShowForm(false);
      setForm(blankVehicle);
      await loadVehicles();
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Vehicle could not be saved.');
    } finally {
      setSaving(false);
    }
  };

  const updateStatus = async (vehicle, status) => {
    setError('');
    try {
      await operationsService.updateVehicleStatus(vehicle.id, status);
      await loadVehicles();
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Vehicle status could not be updated.');
    }
  };

  const deactivate = async (vehicle) => {
    if (!window.confirm(`Deactivate ${vehicle.registration_number}?`)) return;
    setError('');
    try {
      await operationsService.deactivateVehicle(vehicle.id);
      await loadVehicles();
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Vehicle could not be deactivated.');
    }
  };

  return (
    <div className="space-y-5">
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-emerald-800">Fleet operations</p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-slate-900">Vehicle management</h1>
          <p className="mt-1 text-sm text-slate-500">Maintain the existing fleet records and dispatch availability.</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" onClick={loadVehicles} loading={loading}><RefreshCw className="h-3.5 w-3.5" />Refresh</Button>
          <button type="button" onClick={openNew} className="inline-flex items-center gap-2 rounded-lg bg-emerald-700 px-3 py-2 text-xs font-semibold text-white"><Plus className="h-4 w-4" /> Add vehicle</button>
        </div>
      </header>
      {message && <div role="status" className="rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800">{message}</div>}
      {error && <div role="alert" className="rounded-lg border border-danger-200 bg-danger-50 px-4 py-3 text-sm text-danger-700"><div>{error}</div><Button variant="outline" size="sm" onClick={loadVehicles} className="mt-3">Retry</Button></div>}
      {loading && result.vehicles.length === 0 && <Skeleton className="h-72" />}
      {!loading && !error && result.vehicles.length === 0 && <EmptyState title="No vehicles found" description="Add a vehicle to begin fleet planning." />}

      {showForm && (
        <form onSubmit={submit} className="grid gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-sm sm:grid-cols-2 lg:grid-cols-3">
          <h2 className="text-sm font-bold text-slate-900 sm:col-span-2 lg:col-span-3">{editing ? 'Edit vehicle' : 'Register vehicle'}</h2>
          <input aria-label="Vehicle registration number" required className={fieldClass} placeholder="Registration number" value={form.registration_number} onChange={(e) => setForm({ ...form, registration_number: e.target.value })} />
          <select aria-label="Vehicle type" className={fieldClass} value={form.vehicle_type} onChange={(e) => setForm({ ...form, vehicle_type: e.target.value })}>
            {['Garbage Truck', 'Mini Truck', 'Compactor Truck', 'Electric Waste Vehicle', 'Collection Van', 'Truck', 'Pickup', 'Auto', 'Van', 'Compactor'].map((type) => <option key={type}>{type}</option>)}
          </select>
          <input aria-label="Vehicle capacity" type="number" min="0.01" step="0.01" className={fieldClass} placeholder="Capacity" value={form.capacity_kg} onChange={(e) => setForm({ ...form, capacity_kg: e.target.value })} />
          <input aria-label="Vehicle capacity unit" className={fieldClass} placeholder="Capacity unit" value={form.capacity_unit} onChange={(e) => setForm({ ...form, capacity_unit: e.target.value })} />
          <select aria-label="Vehicle fuel type" className={fieldClass} value={form.fuel_type} onChange={(e) => setForm({ ...form, fuel_type: e.target.value })}>
            <option value="">Fuel type</option>{['Diesel', 'Petrol', 'CNG', 'Electric', 'Hybrid', 'Other'].map((fuel) => <option key={fuel}>{fuel}</option>)}
          </select>
          <input aria-label="Vehicle notes" className={fieldClass} placeholder="Notes" value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} />
          <div className="flex items-center gap-2 sm:col-span-2 lg:col-span-3">
            <button disabled={saving} className="rounded-lg bg-emerald-700 px-4 py-2 text-xs font-semibold text-white disabled:opacity-50">{saving ? 'Saving…' : 'Save vehicle'}</button>
            <button type="button" onClick={() => setShowForm(false)} className="rounded-lg border border-slate-200 px-4 py-2 text-xs font-semibold text-slate-700">Cancel</button>
          </div>
        </form>
      )}

      <section className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 px-4 py-3">
          <div className="flex items-center gap-2 text-xs text-slate-500"><CarFront className="h-4 w-4" /> {result.total} vehicles</div>
          <label className="relative"><Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" /><input aria-label="Search vehicles" className={`${fieldClass} pl-9 sm:w-64`} placeholder="Registration number" value={search} onChange={(e) => setSearch(e.target.value)} /></label>
        </div>
        {loading ? <div className="p-10 text-center text-sm text-slate-500">Loading vehicles…</div> : result.vehicles.length === 0 ? (
          <div className="p-10 text-center text-sm text-slate-500">No vehicles found.</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[760px] text-left text-xs">
              <thead className="bg-slate-50 text-[10px] uppercase tracking-wide text-slate-500"><tr><th className="px-4 py-3">Vehicle</th><th className="px-4 py-3">Capacity</th><th className="px-4 py-3">Fuel</th><th className="px-4 py-3">Assigned worker</th><th className="px-4 py-3">Status</th><th className="px-4 py-3">Actions</th></tr></thead>
              <tbody className="divide-y divide-slate-100">
                {result.vehicles.map((vehicle) => (
                  <tr key={vehicle.id}>
                    <td className="px-4 py-3"><div className="font-semibold text-slate-900">{vehicle.registration_number}</div><div className="text-slate-500">{vehicle.vehicle_type}</div></td>
                    <td className="px-4 py-3 text-slate-600">{vehicle.capacity_kg ? `${vehicle.capacity_kg} ${vehicle.capacity_unit || 'kg'}` : '—'}</td>
                    <td className="px-4 py-3 text-slate-600">{vehicle.fuel_type || '—'}</td>
                    <td className="px-4 py-3 text-slate-600">{vehicle.assigned_worker_name || '—'}</td>
                    <td className="px-4 py-3">{vehicle.status === 'On Duty' ? <span className="rounded-md bg-slate-100 px-2 py-1 text-slate-700">On Duty</span> : <select aria-label={`Status for ${vehicle.registration_number}`} value={vehicle.status} onChange={(e) => updateStatus(vehicle, e.target.value)} className="rounded-md border border-slate-200 bg-white px-2 py-1">{['Available', 'Under Maintenance', 'Offline', 'Inactive'].map((status) => <option key={status}>{status}</option>)}</select>}</td>
                    <td className="space-x-3 px-4 py-3"><button type="button" onClick={() => openEdit(vehicle)} className="font-semibold text-emerald-800 hover:underline">Edit</button><button type="button" onClick={() => deactivate(vehicle)} className="font-semibold text-rose-700 hover:underline">Deactivate</button></td>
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
