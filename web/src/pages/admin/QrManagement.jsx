import React, { useState, useEffect } from 'react';
import qrService from '../../services/qrService';
import {
  QrCode,
  Plus,
  RefreshCw,
  Search,
  CheckCircle2,
  XCircle,
  Copy,
  Check,
  AlertTriangle,
  MapPin,
  Calendar,
  Layers,
  ShieldAlert,
  ArrowUpDown,
  Download,
  Eye,
  X,
  FileCheck2,
  Radio
} from 'lucide-react';
import { Button } from '../../components/ui/Button';
import { EmptyState } from '../../components/ui/EmptyState';
import { Skeleton } from '../../components/ui/Skeleton';
import { useToast } from '../../components/ui/Toast';

export default function QrManagement() {
  const [activeTab, setActiveTab] = useState('codes'); // 'codes' | 'verifications'
  const [codes, setCodes] = useState([]);
  const [verifications, setVerifications] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [successMsg, setSuccessMsg] = useState('');

  // Search & Filters
  const [search, setSearch] = useState('');
  const [typeFilter, setTypeFilter] = useState('all');
  const [activeFilter, setActiveFilter] = useState('');

  // Modals
  const [createModalOpen, setCreateModalOpen] = useState(false);
  const [viewCodeModal, setViewCodeModal] = useState(null);
  const [copiedId, setCopiedId] = useState(null);

  // Create form state
  const [formData, setFormData] = useState({
    label: '',
    qr_type: 'Collection Point',
    latitude: '',
    longitude: '',
    address: '',
    collection_task_id: '',
  });
  const [submitting, setSubmitting] = useState(false);
  const { toast } = useToast();

  const fetchCodes = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await qrService.listQr({
        search: search || undefined,
        type: typeFilter !== 'all' ? typeFilter : undefined,
        is_active: activeFilter !== '' ? activeFilter === 'true' : undefined,
      });
      setCodes(res.items || []);
    } catch (err) {
      const message = err.response?.data?.message || 'Failed to load QR codes.';
      setError(message);
      toast({ type: 'danger', title: 'QR codes unavailable', message });
    } finally {
      setLoading(false);
    }
  };

  const fetchVerifications = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await qrService.listVerifications();
      setVerifications(res.items || []);
    } catch (err) {
      const message = err.response?.data?.message || 'Failed to load verification logs.';
      setError(message);
      toast({ type: 'danger', title: 'Verification logs unavailable', message });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (activeTab === 'codes') fetchCodes();
    else fetchVerifications();
  }, [activeTab, typeFilter, activeFilter]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    if (activeTab === 'codes') fetchCodes();
  };

  const handleToggleStatus = async (qr) => {
    try {
      await qrService.updateStatus(qr.id, !qr.is_active);
      setSuccessMsg(`QR code "${qr.label}" ${!qr.is_active ? 'activated' : 'deactivated'}.`);
      toast({ type: 'success', title: 'QR status updated' });
      fetchCodes();
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to update status.');
    }
  };

  const handleRegenerate = async (qr) => {
    if (!window.confirm(`Regenerate token for "${qr.label}"? The old token will be immediately revoked.`)) return;
    try {
      const updated = await qrService.regenerateQr(qr.id);
      setSuccessMsg(`Regenerated new token: ${updated.code}`);
      toast({ type: 'success', title: 'QR token regenerated' });
      fetchCodes();
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to regenerate code.');
    }
  };

  const handleCreateSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setError('');
    try {
      await qrService.generateQr({
        label: formData.label,
        qr_type: formData.qr_type,
        latitude: formData.latitude ? parseFloat(formData.latitude) : undefined,
        longitude: formData.longitude ? parseFloat(formData.longitude) : undefined,
        address: formData.address || undefined,
        collection_task_id: formData.collection_task_id ? parseInt(formData.collection_task_id) : undefined,
      });
      setSuccessMsg('New QR code registered successfully.');
      toast({ type: 'success', title: 'QR code created' });
      setCreateModalOpen(false);
      setFormData({ label: '', qr_type: 'Collection Point', latitude: '', longitude: '', address: '', collection_task_id: '' });
      fetchCodes();
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to create QR code.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleCopy = (text, id) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  return (
    <div className="space-y-6">
      {/* Top action row */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold text-slate-900 tracking-tight">QR Code Management & Verification</h1>
          <p className="text-xs text-slate-500">
            Deploy secure QR identifiers at collection points and audit worker on-site arrival scans.
          </p>
        </div>

        <div className="flex items-center gap-2.5">
          <button
            onClick={() => {
              if (activeTab === 'codes') fetchCodes();
              else fetchVerifications();
            }}
            disabled={loading}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg bg-white border border-slate-200 text-xs font-semibold text-slate-700 hover:bg-slate-50 transition"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
            <span>Refresh</span>
          </button>

          <button
            onClick={() => setCreateModalOpen(true)}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-xs font-semibold text-white shadow-sm transition"
          >
            <Plus className="w-4 h-4" />
            <span>Generate QR Code</span>
          </button>
        </div>
      </div>

      {/* Messages */}
      {error && (
        <div className="p-3.5 rounded-lg bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-rose-600 shrink-0" />
            <span>{error}</span>
          </div>
          <Button variant="outline" size="sm" onClick={activeTab === 'codes' ? fetchCodes : fetchVerifications}>Retry</Button>
        </div>
      )}

      {loading && <Skeleton className="h-72" />}
      {!loading && !error && activeTab === 'codes' && codes.length === 0 && <EmptyState title="No QR codes" description="Create a QR code for a collection point or bin." />}
      {!loading && !error && activeTab === 'verifications' && verifications.length === 0 && <EmptyState title="No verification logs" description="Worker verification attempts will appear here." />}

      {successMsg && (
        <div className="p-3.5 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs flex items-center justify-between">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span>{successMsg}</span>
          </div>
          <button onClick={() => setSuccessMsg('')} className="font-bold underline ml-4">Dismiss</button>
        </div>
      )}

      {/* Tabs */}
      <div className="flex border-b border-slate-200 text-xs font-semibold">
        <button
          onClick={() => setActiveTab('codes')}
          className={`flex items-center gap-2 px-5 py-3 border-b-2 transition ${
            activeTab === 'codes'
              ? 'border-emerald-600 text-emerald-700 font-bold'
              : 'border-transparent text-slate-500 hover:text-slate-700'
          }`}
        >
          <QrCode className="w-4 h-4" />
          <span>Registered QR Codes ({codes.length})</span>
        </button>

        <button
          onClick={() => setActiveTab('verifications')}
          className={`flex items-center gap-2 px-5 py-3 border-b-2 transition ${
            activeTab === 'verifications'
              ? 'border-emerald-600 text-emerald-700 font-bold'
              : 'border-transparent text-slate-500 hover:text-slate-700'
          }`}
        >
          <FileCheck2 className="w-4 h-4" />
          <span>Verification Audit Logs</span>
        </button>
      </div>

      {/* Tab 1: QR Codes */}
      {activeTab === 'codes' && (
        <div className="space-y-4">
          {/* Filter Bar */}
          <form onSubmit={handleSearchSubmit} className="flex flex-wrap items-center gap-3 bg-white p-3.5 rounded-xl border border-slate-200 text-xs">
            <div className="flex-1 min-w-[200px] relative">
              <Search className="w-3.5 h-3.5 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
              <input
                aria-label="Search QR codes"
                type="text"
                placeholder="Search by label, code token, address..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-full pl-9 pr-3 py-1.5 rounded-lg border border-slate-200 focus:outline-none focus:border-emerald-500 text-xs"
              />
            </div>

            <select
              aria-label="Filter QR type"
              value={typeFilter}
              onChange={(e) => setTypeFilter(e.target.value)}
              className="py-1.5 px-3 rounded-lg border border-slate-200 bg-white text-xs outline-none focus:border-emerald-500"
            >
              <option value="all">All Types</option>
              <option value="Collection Point">Collection Point</option>
              <option value="Smart Bin">Smart Bin</option>
              <option value="Facility">Facility</option>
            </select>

            <select
              aria-label="Filter QR status"
              value={activeFilter}
              onChange={(e) => setActiveFilter(e.target.value)}
              className="py-1.5 px-3 rounded-lg border border-slate-200 bg-white text-xs outline-none focus:border-emerald-500"
            >
              <option value="">All Statuses</option>
              <option value="true">Active Only</option>
              <option value="false">Deactivated Only</option>
            </select>

            <button
              type="submit"
              className="px-4 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white font-medium"
            >
              Filter
            </button>
          </form>

          {/* Table */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
            {codes.length === 0 ? (
              <div className="p-12 text-center text-slate-400 space-y-2">
                <QrCode className="w-8 h-8 mx-auto text-slate-300" />
                <p className="text-sm font-medium text-slate-600">No QR codes registered.</p>
                <p className="text-xs text-slate-400">Click "Generate QR Code" to register a new collection point.</p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead className="bg-slate-50 border-b border-slate-100 text-slate-500 uppercase tracking-wider font-semibold">
                    <tr>
                      <th className="py-3 px-4">Label & Type</th>
                      <th className="py-3 px-4">QR Token</th>
                      <th className="py-3 px-4">Coordinates / Location</th>
                      <th className="py-3 px-4">Linked Task</th>
                      <th className="py-3 px-4">Status</th>
                      <th className="py-3 px-4 text-right">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 text-slate-700 font-normal">
                    {codes.map((qr) => (
                      <tr key={qr.id} className="hover:bg-slate-50/70 transition">
                        <td className="py-3.5 px-4">
                          <div className="font-bold text-slate-900">{qr.label}</div>
                          <div className="text-[11px] text-slate-500">{qr.qr_type}</div>
                        </td>
                        <td className="py-3.5 px-4 font-mono text-[11px]">
                          <div className="flex items-center gap-1.5">
                            <span className="bg-slate-100 px-2 py-0.5 rounded text-slate-700">{qr.code}</span>
                            <button
                              onClick={() => handleCopy(qr.code, qr.id)}
                              className="text-slate-400 hover:text-slate-600 p-1 rounded"
                              title="Copy code"
                            >
                              {copiedId === qr.id ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5" />}
                            </button>
                          </div>
                        </td>
                        <td className="py-3.5 px-4">
                          {qr.latitude && qr.longitude ? (
                            <div className="flex items-center gap-1 text-[11px] text-slate-600">
                              <MapPin className="w-3 h-3 text-emerald-600 shrink-0" />
                              <span>{qr.latitude.toFixed(4)}, {qr.longitude.toFixed(4)}</span>
                            </div>
                          ) : (
                            <span className="text-slate-400 text-[11px]">No GPS bound</span>
                          )}
                          {qr.address && <div className="text-[10px] text-slate-400 truncate max-w-[180px]">{qr.address}</div>}
                        </td>
                        <td className="py-3.5 px-4">
                          {qr.task_code ? (
                            <span className="font-mono text-[11px] bg-blue-50 text-blue-700 px-2 py-0.5 rounded font-medium">
                              {qr.task_code}
                            </span>
                          ) : (
                            <span className="text-slate-400 text-[11px]">General Point</span>
                          )}
                        </td>
                        <td className="py-3.5 px-4">
                          <span
                            className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold ${
                              qr.is_active
                                ? 'bg-emerald-100 text-emerald-800'
                                : 'bg-slate-100 text-slate-600'
                            }`}
                          >
                            {qr.is_active ? 'Active' : 'Deactivated'}
                          </span>
                        </td>
                        <td className="py-3.5 px-4 text-right">
                          <div className="flex items-center justify-end gap-1.5">
                            <button
                              onClick={() => setViewCodeModal(qr)}
                              className="p-1.5 text-slate-600 hover:text-emerald-700 hover:bg-emerald-50 rounded-lg transition"
                              title="View & Print QR Code"
                            >
                              <Eye className="w-4 h-4" />
                            </button>

                            <button
                              onClick={() => handleToggleStatus(qr)}
                              className={`p-1.5 rounded-lg transition ${
                                qr.is_active
                                  ? 'text-amber-600 hover:bg-amber-50'
                                  : 'text-emerald-600 hover:bg-emerald-50'
                              }`}
                              title={qr.is_active ? 'Deactivate QR' : 'Activate QR'}
                            >
                              {qr.is_active ? <XCircle className="w-4 h-4" /> : <CheckCircle2 className="w-4 h-4" />}
                            </button>

                            <button
                              onClick={() => handleRegenerate(qr)}
                              className="p-1.5 text-slate-400 hover:text-rose-600 hover:bg-rose-50 rounded-lg transition"
                              title="Regenerate token (Revoke old)"
                            >
                              <RefreshCw className="w-4 h-4" />
                            </button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Tab 2: Verification Logs */}
      {activeTab === 'verifications' && (
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
          {verifications.length === 0 ? (
            <div className="p-12 text-center text-slate-400 space-y-2">
              <FileCheck2 className="w-8 h-8 mx-auto text-slate-300" />
              <p className="text-sm font-medium text-slate-600">No verification events logged yet.</p>
              <p className="text-xs text-slate-400">Worker QR scans and manual entries will appear here in real-time.</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 border-b border-slate-100 text-slate-500 uppercase tracking-wider font-semibold">
                  <tr>
                    <th className="py-3 px-4">Timestamp</th>
                    <th className="py-3 px-4">Scanned Token / Code</th>
                    <th className="py-3 px-4">Assignment / Task</th>
                    <th className="py-3 px-4">Method</th>
                    <th className="py-3 px-4">GPS Proximity</th>
                    <th className="py-3 px-4">Status & Details</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-slate-700 font-normal">
                  {verifications.map((v) => (
                    <tr key={v.id} className="hover:bg-slate-50/70 transition">
                      <td className="py-3.5 px-4 text-slate-500 text-[11px] whitespace-nowrap">
                        {new Date(v.verified_at).toLocaleString()}
                      </td>
                      <td className="py-3.5 px-4 font-mono text-[11px]">
                        <span className="bg-slate-100 px-2 py-0.5 rounded text-slate-700">{v.scanned_code}</span>
                      </td>
                      <td className="py-3.5 px-4">
                        <div className="font-semibold text-slate-900">Assignment #{v.assignment_id}</div>
                        <div className="text-[10px] text-slate-500">Worker ID #{v.worker_id}</div>
                      </td>
                      <td className="py-3.5 px-4">
                        <span className="inline-flex items-center gap-1 text-[11px] font-medium text-slate-600 bg-slate-100 px-2 py-0.5 rounded">
                          {v.verification_method}
                        </span>
                      </td>
                      <td className="py-3.5 px-4 text-[11px]">
                        {v.distance_meters !== null ? (
                          <span className={v.distance_meters <= 500 ? 'text-emerald-700 font-medium' : 'text-rose-700 font-medium'}>
                            {v.distance_meters} m away
                          </span>
                        ) : (
                          <span className="text-slate-400">GPS not provided</span>
                        )}
                      </td>
                      <td className="py-3.5 px-4">
                        <div className="flex items-center gap-2">
                          <span
                            className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold ${
                              v.verification_status === 'Verified'
                                ? 'bg-emerald-100 text-emerald-800'
                                : 'bg-rose-100 text-rose-800'
                            }`}
                          >
                            {v.verification_status}
                          </span>
                          {v.failure_reason && (
                            <span className="text-[10px] text-rose-600 truncate max-w-[200px]" title={v.failure_reason}>
                              {v.failure_reason}
                            </span>
                          )}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* Create Modal */}
      {createModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/40 backdrop-blur-sm p-4">
          <div className="bg-white rounded-2xl max-w-lg w-full p-6 shadow-2xl border border-slate-200 space-y-5 animate-in fade-in zoom-in-95">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <h2 className="text-base font-bold text-slate-900">Generate Collection Point QR Code</h2>
              <button type="button" aria-label="Close QR creation dialog" onClick={() => setCreateModalOpen(false)} className="text-slate-400 hover:text-slate-600">
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleCreateSubmit} className="space-y-4 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Point / Bin Label *</label>
                <input
                  aria-label="QR point label"
                  type="text"
                  required
                  placeholder="e.g. Dadar West Market Smart Bin #4"
                  value={formData.label}
                  onChange={(e) => setFormData({ ...formData, label: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg border border-slate-200 outline-none focus:border-emerald-500 text-xs"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">QR Type</label>
                  <select
                    aria-label="QR code type"
                    value={formData.qr_type}
                    onChange={(e) => setFormData({ ...formData, qr_type: e.target.value })}
                    className="w-full px-3 py-2 rounded-lg border border-slate-200 outline-none focus:border-emerald-500 text-xs bg-white"
                  >
                    <option value="Collection Point">Collection Point</option>
                    <option value="Smart Bin">Smart Bin</option>
                    <option value="Facility">Facility</option>
                  </select>
                </div>

                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Optional Task ID</label>
                  <input
                    aria-label="QR collection task ID"
                    type="number"
                    placeholder="e.g. 14"
                    value={formData.collection_task_id}
                    onChange={(e) => setFormData({ ...formData, collection_task_id: e.target.value })}
                    className="w-full px-3 py-2 rounded-lg border border-slate-200 outline-none focus:border-emerald-500 text-xs"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Latitude</label>
                  <input
                    aria-label="QR latitude"
                    type="number"
                    step="any"
                    placeholder="e.g. 19.0178"
                    value={formData.latitude}
                    onChange={(e) => setFormData({ ...formData, latitude: e.target.value })}
                    className="w-full px-3 py-2 rounded-lg border border-slate-200 outline-none focus:border-emerald-500 text-xs"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Longitude</label>
                  <input
                    aria-label="QR longitude"
                    type="number"
                    step="any"
                    placeholder="e.g. 72.8478"
                    value={formData.longitude}
                    onChange={(e) => setFormData({ ...formData, longitude: e.target.value })}
                    className="w-full px-3 py-2 rounded-lg border border-slate-200 outline-none focus:border-emerald-500 text-xs"
                  />
                </div>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Street Address</label>
                <input
                  aria-label="QR street address"
                  type="text"
                  placeholder="e.g. Senapati Bapat Marg, Dadar West, Mumbai"
                  value={formData.address}
                  onChange={(e) => setFormData({ ...formData, address: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg border border-slate-200 outline-none focus:border-emerald-500 text-xs"
                />
              </div>

              <div className="flex justify-end gap-2 pt-3 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setCreateModalOpen(false)}
                  className="px-4 py-2 rounded-lg border border-slate-200 text-slate-700 hover:bg-slate-50 font-medium"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submitting}
                  className="px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white font-semibold flex items-center gap-1.5"
                >
                  {submitting && <RefreshCw className="w-3.5 h-3.5 animate-spin" />}
                  <span>Register QR Identifier</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* View & Print QR Modal */}
      {viewCodeModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/40 backdrop-blur-sm p-4">
          <div className="bg-white rounded-2xl max-w-sm w-full p-6 shadow-2xl border border-slate-200 text-center space-y-4 animate-in fade-in zoom-in-95">
            <div className="flex justify-between items-center">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">{viewCodeModal.qr_type}</span>
              <button type="button" aria-label="Close QR details" onClick={() => setViewCodeModal(null)} className="text-slate-400 hover:text-slate-600">
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="p-4 bg-slate-50 rounded-2xl border border-slate-100 flex flex-col items-center justify-center space-y-3">
              {/* Display code frame */}
              <div className="w-48 h-48 bg-white border-4 border-slate-900 rounded-xl flex flex-col items-center justify-center p-3 shadow-inner">
                <QrCode className="w-24 h-24 text-slate-900" />
                <span className="text-[10px] font-mono font-bold text-slate-800 mt-2 break-all">{viewCodeModal.code}</span>
              </div>
              <div className="text-xs font-bold text-slate-900">{viewCodeModal.label}</div>
              {viewCodeModal.address && <div className="text-[11px] text-slate-500">{viewCodeModal.address}</div>}
            </div>

            <div className="flex gap-2">
              <button
                onClick={() => handleCopy(viewCodeModal.code, viewCodeModal.id)}
                className="flex-1 py-2 px-3 rounded-xl bg-slate-100 hover:bg-slate-200 text-xs font-semibold text-slate-700 flex items-center justify-center gap-1"
              >
                <Copy className="w-3.5 h-3.5" />
                <span>Copy Token</span>
              </button>
              <button
                onClick={() => window.print()}
                className="flex-1 py-2 px-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-xs font-semibold text-white flex items-center justify-center gap-1"
              >
                <Download className="w-3.5 h-3.5" />
                <span>Print Placard</span>
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

