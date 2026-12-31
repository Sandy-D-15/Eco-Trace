import api from './api';

export const duplicateService = {
  // Get pending duplicate review queue for admin
  async getPendingReviews({
    page = 1,
    perPage = 20,
    status = 'Pending Review',
    search = '',
    dateFrom = '',
    dateTo = '',
    likelihood = 'all',
  } = {}) {
    const response = await api.get('/duplicates/pending', {
      params: {
        page,
        per_page: perPage,
        status,
        search: search || undefined,
        date_from: dateFrom || undefined,
        date_to: dateTo || undefined,
        likelihood: likelihood === 'all' ? undefined : likelihood,
      },
    });
    return response.data.data;
  },

  // Get matches for a specific report
  async getMatchesForReport(reportId) {
    const response = await api.get(`/duplicates/report/${reportId}`);
    return response.data.data;
  },

  // Get single match details with both reports
  async getMatchDetails(matchId) {
    const response = await api.get(`/duplicates/${matchId}`);
    return response.data.data;
  },

  // Review a match (Admin action)
  async reviewMatch(matchId, reviewStatus, notes = null) {
    const response = await api.patch(`/duplicates/${matchId}/review`, {
      review_status: reviewStatus,
      notes,
    });
    return response.data.data;
  },

  // Manually trigger a duplicate check
  async manualCheck(reportId) {
    const response = await api.post('/duplicates/check', {
      report_id: reportId,
    });
    return response.data.data;
  },
};

export default duplicateService;
