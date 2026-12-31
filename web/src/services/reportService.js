import api from './api';

export const reportService = {
  // Fetch allowed categories
  async getCategories() {
    const response = await api.get('/reports/categories');
    return response.data.data;
  },

  // Submit a new citizen waste report with optional photo & GPS
  async submitReport(formData) {
    const response = await api.post('/reports', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // Fetch logged-in resident's reports
  async getMyReports(status = 'all', page = 1) {
    const response = await api.get('/reports/my', {
      params: { status, page },
    });
    return response.data.data;
  },

  // Fetch single report details
  async getReportById(id) {
    const response = await api.get(`/reports/${id}`);
    return response.data.data;
  },

  // Update a pending report
  async updateReport(id, data) {
    const response = await api.put(`/reports/${id}`, data);
    return response.data.data;
  },

  // Delete a pending report
  async deleteReport(id) {
    const response = await api.delete(`/reports/${id}`);
    return response.data;
  },
};

export default reportService;

