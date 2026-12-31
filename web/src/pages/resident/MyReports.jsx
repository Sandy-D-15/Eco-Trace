import React, { useState, useEffect } from 'react';
import reportService from '../../services/reportService';
import ReportCard from '../../components/reports/ReportCard';
import { 
  FileText, 
  RefreshCw, 
  Filter, 
  Search, 
  Inbox, 
  AlertCircle,
  Plus
} from 'lucide-react';
import { Button } from '../../components/ui/Button';
import { EmptyState } from '../../components/ui/EmptyState';
import { Input } from '../../components/ui/Input';
import { Modal } from '../../components/ui/Modal';
import { Select } from '../../components/ui/Select';
import { Skeleton } from '../../components/ui/Skeleton';
import { useToast } from '../../components/ui/Toast';

export default function MyReports({ onNewReportClick }) {
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activeFilter, setActiveFilter] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [editingReport, setEditingReport] = useState(null);
  const [editTitle, setEditTitle] = useState('');
  const [editCategory, setEditCategory] = useState('');
  const [editPriority, setEditPriority] = useState('medium');
  const [updating, setUpdating] = useState(false);
  const [editError, setEditError] = useState('');
  const { toast } = useToast();

  const fetchReports = async (status = activeFilter) => {
    setLoading(true);
    setError(null);
    try {
      const data = await reportService.getMyReports(status);
      setReports(data.reports || []);
    } catch (err) {
      setError(err.response?.data?.message || err.message || 'Failed to load reports');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchReports(activeFilter);
  }, [activeFilter]);

  const handleDelete = async (reportId) => {
    if (!window.confirm('Are you sure you want to cancel and delete this pending report?')) {
      return;
    }
    try {
      await reportService.deleteReport(reportId);
      setReports(reports.filter((r) => r.id !== reportId));
      toast({ type: 'success', title: 'Report deleted' });
    } catch (err) {
      toast({ type: 'danger', title: 'Delete failed', message: err.response?.data?.message || 'Failed to delete report' });
    }
  };

  const handleStartEdit = (report) => {
    setEditingReport(report);
    setEditTitle(report.title);
    setEditCategory(report.waste_category);
    setEditPriority(report.priority || 'medium');
  };

  const handleSaveEdit = async (e) => {
    e.preventDefault();
    if (!editingReport) return;
    setUpdating(true);
    setEditError('');
    if (!editTitle.trim()) {
      setEditError('Title is required.');
      setUpdating(false);
      return;
    }
    try {
      const updated = await reportService.updateReport(editingReport.id, {
        title: editTitle,
        waste_category: editCategory,
        priority: editPriority,
      });
      setReports(reports.map((r) => (r.id === editingReport.id ? updated : r)));
      setEditingReport(null);
      toast({ type: 'success', title: 'Report updated' });
    } catch (err) {
      const message = err.response?.data?.message || 'Failed to update report';
      setEditError(message);
      toast({ type: 'danger', title: 'Update failed', message });
    } finally {
      setUpdating(false);
    }
  };

  const filterTabs = [
    { id: 'all', label: 'All Reports' },
    { id: 'pending', label: 'Pending' },
    { id: 'under review', label: 'Under Review' },
    { id: 'approved', label: 'Approved' },
    { id: 'assigned', label: 'Assigned' },
    { id: 'collected', label: 'Collected' },
  ];

  const filteredReports = reports.filter((r) => {
    if (!searchQuery.trim()) return true;
    const q = searchQuery.toLowerCase();
    return (
      r.title?.toLowerCase().includes(q) ||
      r.report_code?.toLowerCase().includes(q) ||
      r.waste_category?.toLowerCase().includes(q) ||
      r.address?.toLowerCase().includes(q)
    );
  });

  return (
    <div className="space-y-6">
      {/* Header and Controls */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 flex items-center space-x-2">
            <FileText className="w-6 h-6 text-emerald-600" />
            <span>My Submitted Waste Reports</span>
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Track real-time status of your garbage reports from submission to verification and collection.
          </p>
        </div>

        <div className="flex items-center space-x-2">
          <button
            onClick={() => fetchReports()}
            disabled={loading}
            className="p-2 rounded-lg bg-white border border-slate-200 text-slate-600 hover:text-emerald-700 hover:bg-slate-50 transition shadow-sm"
            title="Refresh reports"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          </button>
          {onNewReportClick && (
            <button
              onClick={onNewReportClick}
              className="inline-flex items-center space-x-1.5 px-3.5 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-xs shadow-sm transition"
            >
              <Plus className="w-4 h-4" />
              <span>Report New Waste</span>
            </button>
          )}
        </div>
      </div>

      {/* Filter Tabs and Search Bar */}
      <div className="bg-white rounded-xl border border-slate-200 p-3 shadow-sm flex flex-col md:flex-row items-center justify-between gap-3">
        {/* Status Pills */}
        <div className="flex flex-wrap gap-1 w-full md:w-auto">
          {filterTabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveFilter(tab.id)}
              className={`text-xs font-medium px-3 py-1.5 rounded-lg transition ${
                activeFilter === tab.id
                  ? 'bg-forest-900 text-white shadow-sm'
                  : 'text-slate-600 hover:bg-slate-100'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Search Input */}
        <div className="relative w-full md:w-64">
          <input
            aria-label="Search my reports"
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search by code, title, area..."
            className="w-full text-xs pl-8 pr-3 py-1.5 border border-slate-200 rounded-lg focus:outline-none focus:ring-1 focus:ring-emerald-500 bg-slate-50 focus:bg-white"
          />
          <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-2.5" />
        </div>
      </div>

      {/* Content Area */}
      {loading ? (
        <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3].map((item) => <Skeleton key={item} className="h-64" />)}
        </div>
      ) : error ? (
        <div role="alert" className="rounded-xl border border-danger-200 bg-danger-50 p-5 text-sm text-danger-700 dark:border-danger-500/30 dark:bg-danger-500/10">
          <div className="flex items-center gap-2"><AlertCircle className="h-4 w-4" />{error}</div>
          <Button variant="outline" size="sm" onClick={() => fetchReports()} className="mt-3">Retry</Button>
        </div>
      ) : filteredReports.length === 0 ? (
        <EmptyState
          icon={Inbox}
          title="No reports found"
          description={activeFilter !== 'all' ? `There are no reports with '${activeFilter}' status.` : 'Submit your first waste report to begin tracking collection.'}
          action={onNewReportClick && <Button onClick={onNewReportClick}><Plus className="h-4 w-4" />Submit first report</Button>}
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {filteredReports.map((report) => (
            <ReportCard
              key={report.id}
              report={report}
              onEdit={report.status === 'Pending' ? handleStartEdit : null}
              onDelete={report.status === 'Pending' ? handleDelete : null}
            />
          ))}
        </div>
      )}

      {/* Edit Modal */}
      <Modal open={Boolean(editingReport)} onClose={() => setEditingReport(null)} title={editingReport ? `Edit report: ${editingReport.report_code}` : 'Edit report'} description="You can edit details while the report is Pending.">
            <form onSubmit={handleSaveEdit} className="space-y-4 text-xs">
              <Input label="Title" value={editTitle} onChange={(e) => setEditTitle(e.target.value)} error={editError} required />
              <Select
                label="Category"
                  value={editCategory}
                  onChange={(e) => setEditCategory(e.target.value)}
                >
                  {['Plastic', 'Paper', 'Glass', 'Metal', 'Organic', 'E-Waste', 'Construction Waste', 'Mixed Waste', 'Other'].map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
              </Select>
              <Select
                label="Priority"
                  value={editPriority}
                  onChange={(e) => setEditPriority(e.target.value)}
                >
                  <option value="low">Low</option>
                  <option value="medium">Medium</option>
                  <option value="high">High</option>
                  <option value="urgent">Urgent</option>
              </Select>

              <div className="pt-2 flex items-center justify-end space-x-2">
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => setEditingReport(null)}
                >
                  Cancel
                </Button>
                <Button
                  type="submit"
                  loading={updating}
                >
                  {updating ? 'Saving...' : 'Save Changes'}
                </Button>
              </div>
            </form>
      </Modal>
    </div>
  );
}

