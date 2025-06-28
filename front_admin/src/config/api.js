// API Configuration
export const API_BASE_URL = 'http://localhost:8000/api/v1';

// API Endpoints
const API_ENDPOINTS = {
  // Authentication
  LOGIN: 'auth/admin/login',
  LOGOUT: 'auth/admin/logout',
  REFRESH_TOKEN: 'auth/admin/refresh',
  PROFILE: 'auth/admin/profile',
  
  // Admin endpoints
  ADMINS: '/admin/admins',
  ADMIN_BY_ID: (id) => `/admin/admins/${id}`,
  
  // User endpoints
  USERS: '/admin/users',
  USER_BY_ID: (id) => `/admin/users/${id}`,
  
  // Student endpoints
  STUDENTS: '/admin/students',
  STUDENT_BY_ID: (id) => `/admin/students/${id}`,
  
  // Employer endpoints
  EMPLOYERS: '/admin/employers',
  EMPLOYER_BY_ID: (id) => `/admin/employers/${id}`,
};

export default API_ENDPOINTS; 