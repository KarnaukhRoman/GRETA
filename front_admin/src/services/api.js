import { API_BASE_URL } from '../config/api';

class ApiService {
  constructor() {
    this.baseURL = API_BASE_URL;
  }

  // Token management
  getAuthToken() {
    return localStorage.getItem('access_token');
  }

  setAuthToken(token) {
    localStorage.setItem('access_token', token);
  }

  removeAuthToken() {
    console.log('🔴 REMOVING ACCESS TOKEN - Stack trace:', new Error().stack);
    localStorage.removeItem('access_token');
  }

  getRefreshToken() {
    return localStorage.getItem('refresh_token');
  }

  setRefreshToken(token) {
    localStorage.setItem('refresh_token', token);
  }

  removeRefreshToken() {
    console.log('🔴 REMOVING REFRESH TOKEN - Stack trace:', new Error().stack);
    localStorage.removeItem('refresh_token');
  }

  // Request helper
  async makeRequest(endpoint, options = {}) {
    let token = this.getAuthToken();
    const refreshToken = this.getRefreshToken();
    const fullUrl = `${this.baseURL}${endpoint}`;
    console.log('🌐 Making request to:', fullUrl);
    console.log('🔑 Current tokens - Access:', !!token, 'Refresh:', !!refreshToken);
    
    const config = {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    };

    // If no access token but refresh token exists, try to refresh first
    if (!token && refreshToken) {
      console.log('🔄 No access token found, but refresh token exists. Attempting to refresh...');
      const refreshed = await this.refreshToken();
      if (refreshed) {
        token = this.getAuthToken();
        console.log('✅ Token refreshed successfully, proceeding with request...');
      } else {
        console.log('❌ Token refresh failed, redirecting to login...');
        this.removeAuthToken();
        this.removeRefreshToken();
        window.location.href = '/login';
        throw new Error('Authentication failed');
      }
    }

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    try {
      const response = await fetch(fullUrl, config);
      
      if (response.status === 401) {
        console.log('Received 401, attempting token refresh...');
        // Token expired, try to refresh
        const refreshed = await this.refreshToken();
        if (refreshed) {
          console.log('Token refreshed successfully, retrying request...');
          // Retry the request with new token
          config.headers.Authorization = `Bearer ${this.getAuthToken()}`;
          const retryResponse = await fetch(fullUrl, config);
          return this.handleResponse(retryResponse);
        } else {
          console.log('Token refresh failed, redirecting to login...');
          // Refresh failed, redirect to login
          this.removeAuthToken();
          this.removeRefreshToken();
          window.location.href = '/login';
          throw new Error('Authentication failed');
        }
      }

      return this.handleResponse(response);
    } catch (error) {
      console.error('API request failed:', error);
      
      // Handle network errors (backend not available)
      if (error.name === 'TypeError' && error.message.includes('fetch')) {
        throw new Error('Backend server is not available. Please make sure the backend is running.');
      }
      
      // Handle connection refused or other network errors
      if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
        throw new Error('Cannot connect to backend server. Please check if the server is running on http://localhost:8000');
      }
      
      throw error;
    }
  }

  async handleResponse(response) {
    console.log('Response status:', response.status, 'URL:', response.url);
    
    if (!response.ok) {
      let errorMessage = 'Request failed';
      
      // Handle specific HTTP status codes
      if (response.status === 500) {
        errorMessage = 'Internal server error. The backend server may be experiencing issues.';
      } else if (response.status === 404) {
        errorMessage = 'Resource not found. The requested endpoint may not exist.';
      } else if (response.status === 403) {
        errorMessage = 'Access forbidden. You may not have permission to access this resource.';
      } else if (response.status === 401) {
        errorMessage = 'Unauthorized. Please log in again.';
      } else if (response.status === 0) {
        errorMessage = 'Network error. Cannot connect to the server. Please check if the backend is running.';
      }
      
      try {
        const errorData = await response.json();
        console.log('Error response data:', errorData);
        if (errorData.detail) {
          errorMessage = errorData.detail;
        } else if (errorData.message) {
          errorMessage = errorData.message;
        } else if (typeof errorData === 'string') {
          errorMessage = errorData;
        } else if (Array.isArray(errorData)) {
          errorMessage = errorData.map(err => err.msg || err.message || 'Validation error').join(', ');
        }
      } catch (e) {
        // If we can't parse JSON, use the default error message
        console.log('Could not parse error response as JSON:', e);
      }
      
      throw new Error(errorMessage);
    }

    const contentType = response.headers.get('content-type');
    if (contentType && contentType.includes('application/json')) {
      const data = await response.json();
      console.log('Response data:', data);
      return data;
    }
    
    const textData = await response.text();
    console.log('Response text:', textData);
    return textData;
  }

  async refreshToken() {
    const refreshToken = this.getRefreshToken();
    console.log('🔄 refreshToken() called, refresh token exists:', !!refreshToken);
    
    if (!refreshToken) {
      console.log('❌ No refresh token available');
      return false;
    }

    console.log('Attempting to refresh token...');
    
    try {
      const refreshUrl = `${this.baseURL}/admin/auth/refresh`;
      console.log('🔄 Sending refresh request to:', refreshUrl);
      
      const response = await fetch(refreshUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          refresh_token: refreshToken,
        }),
      });

      console.log('Refresh response status:', response.status);

      if (response.ok) {
        const data = await response.json();
        console.log('✅ Refresh successful, new access token received');
        
        this.setAuthToken(data.access_token);
        if (data.refresh_token) {
          this.setRefreshToken(data.refresh_token);
          console.log('New refresh token also received');
        }
        return true;
      } else {
        // Handle specific error responses
        let errorMessage = 'Token refresh failed';
        try {
          const errorData = await response.json();
          if (errorData.detail) {
            errorMessage = errorData.detail;
          } else if (errorData.message) {
            errorMessage = errorData.message;
          }
        } catch (e) {
          // If we can't parse JSON, use status-based message
          if (response.status === 401) {
            errorMessage = 'Refresh token is invalid or expired';
          } else if (response.status === 403) {
            errorMessage = 'Access forbidden during token refresh';
          } else if (response.status === 500) {
            errorMessage = 'Server error during token refresh';
          }
        }
        
        console.error('Token refresh failed:', errorMessage);
        return false;
      }
    } catch (error) {
      console.error('Token refresh network error:', error);
      return false;
    }
  }

  // Authentication
  async login(credentials) {
    const response = await fetch(`${this.baseURL}/admin/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
      body: credentials, // credentials уже является URLSearchParams
    });

    const data = await this.handleResponse(response);
    
    if (data.access_token) {
      this.setAuthToken(data.access_token);
      if (data.refresh_token) {
        this.setRefreshToken(data.refresh_token);
      }
    }

    return data;
  }

  async logout() {
    try {
      const refreshToken = this.getRefreshToken();
      if (refreshToken) {
        await fetch(`${this.baseURL}/admin/auth/logout`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            refresh_token: refreshToken,
          }),
        });
      }
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      this.removeAuthToken();
      this.removeRefreshToken();
    }
  }

  // Admin operations
  async getAdmins(status = 'active') {
    const params = status ? `?status=${status}` : '';
    return this.makeRequest(`/admin/admins${params}`);
  }

  async createAdmin(adminData) {
    return this.makeRequest('/admin/admins', {
      method: 'POST',
      body: JSON.stringify(adminData),
    });
  }

  async updateAdmin(id, adminData) {
    return this.makeRequest(`/admin/admins/${id}`, {
      method: 'PUT',
      body: JSON.stringify(adminData),
    });
  }

  async deleteAdmin(id) {
    return this.makeRequest(`/admin/admins/${id}`, {
      method: 'DELETE',
    });
  }

  // User operations
  async getUsers(status = 'active') {
    const params = status ? `?status=${status}` : '';
    const url = `/admin/users${params}`;
    console.log('getUsers URL:', url, 'Status filter:', status);
    return this.makeRequest(url);
  }

  async createUser(userData) {
    return this.makeRequest('/admin/users', {
      method: 'POST',
      body: JSON.stringify(userData),
    });
  }

  async updateUser(id, userData) {
    return this.makeRequest(`/admin/users/${id}`, {
      method: 'PUT',
      body: JSON.stringify(userData),
    });
  }

  async deleteUser(id) {
    return this.makeRequest(`/admin/users/${id}`, {
      method: 'DELETE',
    });
  }

  // Student operations
  async getStudents(status = 'active') {
    const params = status ? `?status=${status}` : '';
    return this.makeRequest(`/admin/students${params}`);
  }

  async createStudent(studentData) {
    return this.makeRequest('/admin/students', {
      method: 'POST',
      body: JSON.stringify(studentData),
    });
  }

  async updateStudent(id, studentData) {
    return this.makeRequest(`/admin/students/${id}`, {
      method: 'PUT',
      body: JSON.stringify(studentData),
    });
  }

  async deleteStudent(id) {
    return this.makeRequest(`/admin/students/${id}`, {
      method: 'DELETE',
    });
  }

  // Employer operations
  async getEmployers(status = 'active') {
    const params = status ? `?status=${status}` : '';
    return this.makeRequest(`/admin/employers${params}`);
  }

  async createEmployer(employerData) {
    return this.makeRequest('/admin/employers', {
      method: 'POST',
      body: JSON.stringify(employerData),
    });
  }

  async updateEmployer(id, employerData) {
    return this.makeRequest(`/admin/employers/${id}`, {
      method: 'PUT',
      body: JSON.stringify(employerData),
    });
  }

  async deleteEmployer(id) {
    return this.makeRequest(`/admin/employers/${id}`, {
      method: 'DELETE',
    });
  }

  // Statistics operations
  async getAllStats() {
    try {
      const [adminsStats, usersStats, studentsStats, employersStats] = await Promise.all([
        this.makeRequest('/admin/admins/stats'),
        this.makeRequest('/admin/users/stats'),
        this.makeRequest('/admin/students/stats'),
        this.makeRequest('/admin/employers/stats')
      ]);

      return {
        admins: adminsStats,
        users: usersStats,
        students: studentsStats,
        employers: employersStats
      };
    } catch (error) {
      console.error('Error fetching all stats:', error);
      throw error;
    }
  }

  async getAdminsStats() {
    return this.makeRequest('/admin/admins/stats');
  }

  async getUsersStats() {
    return this.makeRequest('/admin/users/stats');
  }

  async getStudentsStats() {
    return this.makeRequest('/admin/students/stats');
  }

  async getEmployersStats() {
    return this.makeRequest('/admin/employers/stats');
  }

  // Profile operations
  async getProfile() {
    return this.makeRequest('/admin/auth/profile');
  }

  async updateProfile(profileData) {
    return this.makeRequest('/admin/auth/profile', {
      method: 'PUT',
      body: JSON.stringify(profileData),
    });
  }
}

const apiService = new ApiService();
export default apiService; 