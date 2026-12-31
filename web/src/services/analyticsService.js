import api from './api';

export const analyticsService = {
  /**
   * Fetches high-level municipal overview analytics and chart time series.
   * @param {Object} params - { range, start_date, end_date }
   */
  async getOverview(params = {}) {
    const res = await api.get('/analytics/overview', { params });
    return res.data?.data || res.data;
  },

  /**
   * Fetches spatial waste report clusters / confirmed hotspots.
   * @param {Object} params - { radius, min_reports, unresolved_only }
   */
  async getHotspots(params = {}) {
    const res = await api.get('/analytics/hotspots', { params });
    return res.data?.data?.hotspots || res.data?.hotspots || [];
  },

  /**
   * Fetches statistical accumulation predictions and recommended schedules.
   * @param {Object} params - { radius }
   */
  async getPredictions(params = {}) {
    const res = await api.get('/analytics/predictions', { params });
    return res.data?.data?.predictions || res.data?.predictions || [];
  },
};

export default analyticsService;

