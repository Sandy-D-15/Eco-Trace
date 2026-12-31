import api from './api';

const authenticationError = (error, action) => {
  if (!error.response) {
    return new Error(`Could not ${action}: the backend is unreachable. Check your connection and try again.`);
  }

  return error;
};

export const authService = {
  async login(email, password) {
    let response;
    try {
      response = await api.post('/auth/login', { email, password });
    } catch (error) {
      throw authenticationError(error, 'sign in');
    }
    const accessToken = response.data?.access_token;
    if (
      typeof accessToken !== 'string'
      || accessToken.trim() === ''
      || !response.data?.user
    ) {
      throw new Error('Login failed: the backend did not return a valid session.');
    }

    localStorage.setItem('ecotrace_token', accessToken);
    localStorage.setItem('ecotrace_user', JSON.stringify(response.data.user));
    return response.data;
  },

  async register(fullName, email, password, phone) {
    let response;
    try {
      response = await api.post('/auth/register', {
        full_name: fullName,
        email,
        password,
        phone,
      });
    } catch (error) {
      throw authenticationError(error, 'create your account');
    }
    return response.data;
  },

  async getCurrentUser() {
    let response;
    try {
      response = await api.get('/auth/me');
    } catch (error) {
      throw authenticationError(error, 'verify your session');
    }
    return response.data.user;
  },

  logout() {
    localStorage.removeItem('ecotrace_token');
    localStorage.removeItem('ecotrace_user');
  },

  getToken() {
    return localStorage.getItem('ecotrace_token');
  },

  getStoredUser() {
    const userStr = localStorage.getItem('ecotrace_user');
    try {
      return userStr ? JSON.parse(userStr) : null;
    } catch {
      return null;
    }
  },

  isAuthenticated() {
    return !!localStorage.getItem('ecotrace_token');
  },
};

export default authService;

