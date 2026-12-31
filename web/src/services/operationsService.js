import api from './api';

const data = async (request) => (await request).data.data;

const operationsService = {
  getWorkers: (params = {}) => data(api.get('/admin/workers', { params })),
  getAvailableWorkers: () => data(api.get('/admin/workers/available')),
  getUnprofiledWorkers: () => data(api.get('/admin/workers/unprofiled')),
  createExistingWorkerProfile: (userId, payload = {}) =>
    data(api.post(`/admin/workers/${userId}/profile`, payload)),
  createWorker: (payload) => data(api.post('/admin/workers', payload)),
  updateWorker: (id, payload) => data(api.patch(`/admin/workers/${id}`, payload)),
  updateWorkerStatus: (id, availability_status) =>
    data(api.patch(`/admin/workers/${id}/status`, { availability_status })),

  getVehicles: (params = {}) => data(api.get('/admin/vehicles', { params })),
  createVehicle: (payload) => data(api.post('/admin/vehicles', payload)),
  updateVehicle: (id, payload) => data(api.patch(`/admin/vehicles/${id}`, payload)),
  updateVehicleStatus: (id, status) =>
    data(api.patch(`/admin/vehicles/${id}/status`, { status })),
  deactivateVehicle: (id) => data(api.delete(`/admin/vehicles/${id}`)),

  getCollections: (params = {}) => data(api.get('/admin/collections', { params })),
  getAvailableReports: () => data(api.get('/admin/collections/available-reports')),
  createCollection: (payload) => data(api.post('/admin/collections', payload)),
  scheduleCollection: (id, payload) =>
    data(api.patch(`/admin/collections/${id}/schedule`, payload)),
  cancelCollection: (id, reason) =>
    data(api.patch(`/admin/collections/${id}/cancel`, { reason })),
  getAssignments: (params = {}) => data(api.get('/admin/assignments', { params })),
  assignCollection: (id, payload) =>
    data(api.post(`/admin/collections/${id}/assign`, payload)),
  reassignCollection: (id, payload) =>
    data(api.patch(`/admin/assignments/${id}/reassign`, payload)),
  verifyEvidence: (id, verification_status, reason) =>
    data(api.post(`/admin/evidence/${id}/verify`, { verification_status, reason })),
};

export default operationsService;
