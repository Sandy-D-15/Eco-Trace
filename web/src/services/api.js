import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000,
});

// Interceptor to add JWT authorization token if present
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('ecotrace_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

export const checkHealth = async () => {
  try {
    const response = await api.get('/health');
    return response.data;
  } catch (error) {
    return {
      status: 'offline',
      message: 'Backend unavailable',
      database: {
        engine: 'Unavailable',
        status: 'offline',
      },
      timestamp: new Date().toISOString(),
      mode: 'offline',
      error: error.response?.data?.message || error.message || 'Unable to contact the backend.',
    };
  }
};

export default api;

