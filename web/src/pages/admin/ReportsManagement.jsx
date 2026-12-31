import React, { useCallback, useEffect, useState } from 'react';
import { LoaderCircle, RefreshCw } from 'lucide-react';
import ReportFilters from '../../components/admin/ReportFilters';
import ReportTable from '../../components/admin/ReportTable';
import ReportDetails from './ReportDetails';
import adminService from '../../services/adminService';
import { Button } from '../../components/ui/Button';
import { EmptyState } from '../../components/ui/EmptyState';
import { Skeleton } from '../../components/ui/Skeleton';
import { useToast } from '../../components/ui/Toast';

const initialFilters = {
  search: '',
  category: 'all',
  status: 'all',
  priority: 'all',
  date_from: '',
  date_to: '',
};

export default function ReportsManagement({
  initialSearch = '',
  selectedReportId,
  onViewReport,
  onBack,
  onNavigate,
}) {
  const [filters, setFilters] = useState({ ...initialFilters, search: initialSearch });
  const [categories, setCategories] = useState([]);
  const [reports, setReports] = useState([]);
  const [page, setPage] = useState(1);
  const [pagination, setPagination] = useState({ total: 0, pages: 1 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const { toast } = useToast();

  useEffect(() => {
    setFilters((current) => ({ ...current, search: initialSearch }));
  }, [initialSearch]);

  const loadReports = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [result, categoryList] = await Promise.all([
        adminService.getReports({ ...filters, page, per_page: 20 }),
        adminService.getWasteCategories(),
      ]);
      setReports(result.reports || []);
      setPagination({ total: result.total || 0, pages: result.pages || 1 });
      setCategories(categoryList || []);
    } catch (requestError) {
      const message = requestError.response?.data?.message || 'Waste reports could not be loaded.';
      setError(message);
      toast({ type: 'danger', title: 'Reports unavailable', message });
    } finally {
      setLoading(false);
    }
  }, [filters, page]);

  useEffect(() => {
    loadReports();
  }, [loadReports]);

  const changeFilters = (nextFilters) => {
    setPage(1);
    setFilters(nextFilters);
  };

  if (selectedReportId != null) {
    return (
      <ReportDetails
        reportId={selectedReportId}
        onBack={onBack}
        onUpdated={loadReports}
        onNavigate={onNavigate}
      />
    );
  }

  return (
    <div className="space-y-5">
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-emerald-800">Municipal report queue</p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-slate-900">Waste reports</h1>
          <p className="mt-1 text-sm text-slate-500">Review submissions and record status changes with an audit trail.</p>
        </div>
        <Button variant="outline" size="sm" onClick={loadReports} loading={loading}>
          <RefreshCw className={`h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} /> Refresh
        </Button>
      </header>

      <ReportFilters filters={filters} categories={categories} onChange={changeFilters} />
      {error && <div role="alert" className="rounded-lg border border-danger-200 bg-danger-50 px-4 py-3 text-sm text-danger-700 dark:border-danger-500/30 dark:bg-danger-500/10">{error}<Button variant="outline" size="sm" onClick={loadReports} className="ml-3">Retry</Button></div>}

      <section className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="flex items-center justify-between border-b border-slate-100 px-4 py-3">
          <p className="text-xs text-slate-500">{pagination.total.toLocaleString()} report{pagination.total === 1 ? '' : 's'} found</p>
          {loading && <LoaderCircle className="h-4 w-4 animate-spin text-emerald-700" aria-label="Loading reports" />}
        </div>
        {loading && reports.length === 0 ? (
          <div className="p-6"><Skeleton className="h-80" /></div>
        ) : reports.length === 0 ? (
          <div className="p-6"><EmptyState title="No waste reports" description="No reports match the current filters." /></div>
        ) : (
          <ReportTable reports={reports} onSelect={onViewReport} />
        )}
        <div className="flex items-center justify-between border-t border-slate-100 px-4 py-3">
          <button type="button" disabled={loading || page <= 1} onClick={() => setPage((current) => current - 1)} className="rounded-lg border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700 disabled:opacity-40">Previous</button>
          <span className="text-[10px] text-slate-500">Page {page} of {Math.max(pagination.pages, 1)}</span>
          <button type="button" disabled={loading || page >= pagination.pages} onClick={() => setPage((current) => current + 1)} className="rounded-lg border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700 disabled:opacity-40">Next</button>
        </div>
      </section>
    </div>
  );
}
