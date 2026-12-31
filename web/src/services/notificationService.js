import api from './api';

export const notificationService = {
  /**
   * Retrieves notifications for current user with pagination and optional read filter.
   */
  async list(params = {}) {
    const res = await api.get('/notifications', { params });
    return res.data?.data || res.data;
  },

  /**
   * Retrieves total unread notification count.
   */
  async getUnreadCount() {
    const res = await api.get('/notifications/unread-count');
    return res.data?.unread_count || 0;
  },

  /**
   * Marks a single notification as read.
   */
  async markAsRead(notificationId) {
    const res = await api.patch(`/notifications/${notificationId}/read`);
    return res.data?.notification;
  },

  /**
   * Marks all unread notifications for the current user as read.
   */
  async markAllAsRead() {
    const res = await api.post('/notifications/mark-all-read');
    return res.data;
  },
};

export default notificationService;

