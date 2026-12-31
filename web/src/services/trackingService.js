import api from './api';
import { io } from 'socket.io-client';

const trackingService = {
  async getLiveFleet() {
    const response = await api.get('/admin/fleet/live');
    return response.data?.data || [];
  },

  async getLocationHistory({ vehicleId, workerId, assignmentId, date, limit = 200 } = {}) {
    const params = {};
    if (vehicleId) params.vehicle_id = vehicleId;
    if (workerId) params.worker_id = workerId;
    if (assignmentId) params.assignment_id = assignmentId;
    if (date) params.date = date;
    if (limit) params.limit = limit;

    const response = await api.get('/admin/fleet/history', { params });
    return response.data?.data || [];
  },

  connectTrackingSocket(token) {
    const socketHost = typeof window !== 'undefined' && window.location.hostname ? window.location.hostname : 'localhost';
    const backendUrl = import.meta.env.VITE_API_URL
      ? import.meta.env.VITE_API_URL.replace(/\/api\/v1\/?$/, '')
      : `http://${socketHost}:5000`;

    const socket = io(backendUrl, {
      auth: { token },
      transports: ['polling', 'websocket'],
      reconnectionAttempts: 10,
      reconnectionDelay: 2000,
    });

    return socket;
  },
};

export default trackingService;

