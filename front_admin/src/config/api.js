// API Configuration
export const API_BASE_URL = 'http://localhost:8000/api/v1';

// API Endpoints
const API_ENDPOINTS = {
  // Authentication
  LOGIN: '/admin/auth/login',
  LOGOUT: '/admin/auth/logout',
  REFRESH_TOKEN: '/admin/auth/refresh',
  PROFILE: '/admin/auth/me',
  
  // Admin endpoints
  ADMINS: '/admin/admins',
  ADMIN_BY_ID: (id) => `/admin/admins/${id}`,
  ADMINS_STATS: '/admin/admins/stats',
  
  // User endpoints
  USERS: '/admin/users',
  USER_BY_ID: (id) => `/admin/users/${id}`,
  USERS_STATS: '/admin/users/stats',
  
  // Student endpoints
  STUDENTS: '/admin/students',
  STUDENT_BY_ID: (id) => `/admin/students/${id}`,
  STUDENTS_STATS: '/admin/students/stats',
  
  // Employer endpoints
  EMPLOYERS: '/admin/employers',
  EMPLOYER_BY_ID: (id) => `/admin/employers/${id}`,
  EMPLOYERS_STATS: '/admin/employers/stats',
};

export default API_ENDPOINTS; 