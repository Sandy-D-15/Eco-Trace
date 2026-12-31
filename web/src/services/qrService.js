import api from './api';

const qrService = {
  // Admin: Generate a new QR code
  generateQr: async (data) => {
    const res = await api.post('/admin/qr/generate', data);
    return res.data?.data;
  },

  // Admin: List registered QR codes
  listQr: async (params = {}) => {
    const res = await api.get('/admin/qr', { params });
    return res.data?.data;
  },

  // Admin: Get single QR details
  getQr: async (id) => {
    const res = await api.get(`/admin/qr/${id}`);
    return res.data?.data;
  },

  // Admin: Update QR active status
  updateStatus: async (id, isActive) => {
    const res = await api.patch(`/admin/qr/${id}/status`, { is_active: isActive });
    return res.data?.data;
  },

  // Admin: Regenerate compromised QR
  regenerateQr: async (id) => {
    const res = await api.post(`/admin/qr/${id}/regenerate`);
    return res.data?.data;
  },

  // Admin: Verification audit logs
  listVerifications: async (params = {}) => {
    const res = await api.get('/admin/qr/verifications', { params });
    return res.data?.data;
  },
};

export default qrService;

