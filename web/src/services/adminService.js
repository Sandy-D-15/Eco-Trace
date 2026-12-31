import api from './api';

const data = async (request) => (await request).data.data;

export const adminService = {
  getOverview: () => data(api.get('/admin/dashboard/overview')),
  getTrends: (params = {}) => data(api.get('/admin/dashboard/trends', { params })),
  getCategories: () => data(api.get('/admin/dashboard/categories')),
  getStatuses: () => data(api.get('/admin/dashboard/status')),
  getActivity: (limit = 20) => data(api.get('/admin/dashboard/activity', { params: { limit } })),
  getWasteCategories: () => data(api.get('/admin/categories')),
  getReports: (params = {}) => data(api.get('/admin/reports', { params })),
  getReport: (reportId) => data(api.get(`/admin/reports/${reportId}`)),
  approveReport: (reportId) => data(api.patch(`/admin/reports/${reportId}/approve`)),
  rejectReport: (reportId, reason) =>
    data(api.patch(`/admin/reports/${reportId}/reject`, { reason })),
  updateReportStatus: (reportId, status, reason) =>
    data(api.patch(`/admin/reports/${reportId}/status`, { status, reason })),
  getMapReports: (params = {}) => data(api.get('/admin/reports/map', { params })),
};

export default adminService;
