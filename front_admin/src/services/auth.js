import axios from 'axios';

// API configuration
const API_BASE_URL = 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/x-www-form-urlencoded',
    'Accept': 'application/json',
  },
  timeout: 10000,
});

// Auth service
export const authService = {
  /**
   * Login with username and password
   * @param {string} username - Email address
   * @param {string} password - Password
   * @returns {Promise} - Response with access_token and refresh_token
   */
  async login(username, password) {
    try {
      console.log('Attempting login with:', { username });
      
      const formData = new URLSearchParams();
      formData.append('grant_type', 'password');
      formData.append('username', username);
      formData.append('password', password);
      formData.append('scope', '');
      formData.append('client_id', 'string');
      formData.append('client_secret', 'string');

      const response = await api.post('/admin/auth/login', formData);
      
      console.log('Login successful, tokens received');
      
      // Save tokens to localStorage
      if (response.data.access_token) {
        localStorage.setItem('admin_token', response.data.access_token);
        localStorage.setItem('refresh_token', response.data.refresh_token);
      }
      
      return response.data;
    } catch (error) {
      console.error('Login error:', error);
      
      if (error.code === 'ECONNABORTED') {
        throw new Error('Request timeout. Please check your connection.');
      }
      
      if (error.response) {
        console.error('Server error:', error.response.data);
        throw error;
      } else if (error.request) {
        console.error('Network error:', error.request);
        throw new Error('Network error. Please check your connection.');
      } else {
        console.error('Request setup error:', error.message);
        throw new Error('Request failed. Please try again.');
      }
    }
  },

  /**
   * Logout user
   */
  logout() {
    console.log('Logging out user');
    localStorage.removeItem('admin_token');
    localStorage.removeItem('refresh_token');
  },

  /**
   * Check if user is authenticated
   * @returns {boolean}
   */
  isAuthenticated() {
    const token = localStorage.getItem('admin_token');
    return !!token;
  },

  /**
   * Get current access token
   * @returns {string|null}
   */
  getToken() {
    return localStorage.getItem('admin_token');
  },

  /**
   * Refresh access token
   * @returns {Promise}
   */
  async refreshToken() {
    try {
      const refreshToken = localStorage.getItem('refresh_token');
      if (!refreshToken) {
        throw new Error('No refresh token available');
      }

      const formData = new URLSearchParams();
      formData.append('grant_type', 'refresh_token');
      formData.append('refresh_token', refreshToken);
      formData.append('client_id', 'string');
      formData.append('client_secret', 'string');

      const response = await api.post('/admin/auth/refresh', formData);
      
      if (response.data.access_token) {
        localStorage.setItem('admin_token', response.data.access_token);
        if (response.data.refresh_token) {
          localStorage.setItem('refresh_token', response.data.refresh_token);
        }
      }
      
      return response.data;
    } catch (error) {
      console.error('Token refresh error:', error);
      this.logout();
      throw error;
    }
  },
};

// Axios interceptor for adding auth token to requests
api.interceptors.request.use(
  (config) => {
    const token = authService.getToken();
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Axios interceptor for handling token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        await authService.refreshToken();
        const token = authService.getToken();
        originalRequest.headers.Authorization = `Bearer ${token}`;
        return api(originalRequest);
      } catch (refreshError) {
        authService.logout();
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

export default api; 