import api from './api';

const unwrap = async (request) => (await request).data.data;

const workerService = {
  getAssignments: (status = 'all') =>
    unwrap(api.get('/worker/assignments', { params: { status } })),
  acceptAssignment: (assignmentId) =>
    unwrap(api.post(`/worker/assignments/${assignmentId}/accept`)),
  startAssignment: (assignmentId) =>
    unwrap(api.post(`/worker/assignments/${assignmentId}/start`)),
  verifyQr: (payload) => unwrap(api.post('/worker/qr/verify', payload)),
  getCurrentRoute: () => unwrap(api.get('/worker/routes/current')),
};

export default workerService;
