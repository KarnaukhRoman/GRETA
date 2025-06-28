import React, { useState } from 'react';
import apiService from '../../services/api';
import './LoginPage.css';

const LoginPage = ({ onLoginSuccess }) => {
  const [formData, setFormData] = useState({
    username: '',
    password: ''
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const getErrorMessage = (error) => {
    // Проверяем различные типы ошибок
    if (error.message) {
      const message = error.message.toLowerCase();
      
      // Ошибки сети
      if (message.includes('failed to fetch') || 
          message.includes('network error') ||
          message.includes('connection refused') ||
          message.includes('net::err_connection_refused')) {
        return 'Backend server is not available. Please make sure the FastAPI backend is running on http://localhost:8000';
      }
      
      // Ошибки таймаута
      if (message.includes('timeout') || message.includes('time out')) {
        return 'Request timed out. The server is taking too long to respond.';
      }
      
      // Ошибки CORS
      if (message.includes('cors') || message.includes('cross-origin')) {
        return 'CORS error. Please check server configuration.';
      }
      
      // Ошибки HTTP статусов
      if (message.includes('401') || message.includes('unauthorized')) {
        return 'Invalid email or password. Please check your credentials.';
      }
      
      if (message.includes('403') || message.includes('forbidden')) {
        return 'Access denied. You do not have permission to access this resource.';
      }
      
      if (message.includes('404') || message.includes('not found')) {
        return 'Login endpoint not found. Please check server configuration.';
      }
      
      if (message.includes('500') || message.includes('internal server error')) {
        return 'Server error occurred. Please try again later.';
      }
      
      if (message.includes('502') || message.includes('bad gateway')) {
        return 'Server is temporarily unavailable. Please try again later.';
      }
      
      if (message.includes('503') || message.includes('service unavailable')) {
        return 'Service is temporarily unavailable. Please try again later.';
      }
    }
    
    // Если это объект с response
    if (error.response) {
      const status = error.response.status;
      const data = error.response.data;
      
      if (status === 401) {
        return data?.detail || 'Invalid email or password. Please check your credentials.';
      }
      
      if (status === 422) {
        return 'Invalid data format. Please check your input.';
      }
      
      if (status >= 500) {
        return 'Server error occurred. Please try again later.';
      }
      
      return data?.detail || `Error ${status}: ${data?.message || 'Unknown error'}`;
    }
    
    // По умолчанию
    return 'Login failed. Please check your credentials and try again.';
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      // Create URLSearchParams for OAuth2 password flow
      const params = new URLSearchParams();
      params.append('grant_type', 'password');
      params.append('username', formData.username);
      params.append('password', formData.password);
      params.append('scope', '');
      params.append('client_id', 'string');
      params.append('client_secret', 'string');

      const response = await apiService.login(params);
      
      if (response.access_token) {
        // Store token
        localStorage.setItem('access_token', response.access_token);
        if (response.refresh_token) {
          localStorage.setItem('refresh_token', response.refresh_token);
        }
        
        // Notify parent component about successful login
        if (onLoginSuccess) {
          onLoginSuccess();
        }
      } else {
        setError('Invalid response from server');
      }
    } catch (err) {
      console.error('Login error:', err);
      const errorMessage = getErrorMessage(err);
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page">
      <div className="login-container">
        <div className="login-card">
          <div className="login-header">
            <img 
              src="/greta-logo@2x.png" 
              alt="GRETA Logo" 
              className="login-logo"
            />
            <h1>Welcome to GRETA</h1>
            <p>Administrator Login</p>
          </div>

          <form className="login-form" onSubmit={handleSubmit}>
            {error && (
              <div className="error-message">
                <span className="error-icon">⚠️</span>
                <span>{error}</span>
              </div>
            )}

            <div className="form-group">
              <label htmlFor="username">Email</label>
              <input
                type="email"
                id="username"
                name="username"
                value={formData.username}
                onChange={handleInputChange}
                required
                disabled={loading}
                placeholder="Enter your email"
              />
            </div>

            <div className="form-group">
              <label htmlFor="password">Password</label>
              <input
                type="password"
                id="password"
                name="password"
                value={formData.password}
                onChange={handleInputChange}
                required
                disabled={loading}
                placeholder="Enter your password"
              />
            </div>

            <button 
              type="submit" 
              className="login-button"
              disabled={loading}
            >
              {loading ? 'Signing in...' : 'Sign In'}
            </button>
          </form>

          <div className="login-footer">
            <p>© 2024 GRETA. All rights reserved.</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LoginPage; 