import api from './api';

const routeService = {
  async optimizeRoute({ vehicleId, taskIds, startLatitude, startLongitude, applyCapacityConstraint = true }) {
    const response = await api.post('/admin/routes/optimize', {
      vehicle_id: vehicleId,
      task_ids: taskIds,
      start_latitude: startLatitude,
      start_longitude: startLongitude,
      apply_capacity_constraint: applyCapacityConstraint,
    });
    return response.data?.data;
  },

  async saveRoute(payload) {
    const response = await api.post('/admin/routes', payload);
    return response.data?.data;
  },

  async listRoutes({ status, vehicleId } = {}) {
    const params = {};
    if (status) params.status = status;
    if (vehicleId) params.vehicle_id = vehicleId;
    const response = await api.get('/admin/routes', { params });
    return response.data?.data || [];
  },

  async getRoute(routeId) {
    const response = await api.get(`/admin/routes/${routeId}`);
    return response.data?.data;
  },

  async assignRoute(routeId, { workerId }) {
    const response = await api.post(`/admin/routes/${routeId}/assign`, { worker_id: workerId });
    return response.data?.data;
  },

  async updateRouteStatus(routeId, status) {
    const response = await api.patch(`/admin/routes/${routeId}/status`, { status });
    return response.data?.data;
  },
};

export default routeService;

