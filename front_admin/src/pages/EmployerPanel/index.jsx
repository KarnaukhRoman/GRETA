import React, { useState, useEffect } from 'react';
import apiService from '../../services/api';
import StatusFilter from '../../components/StatusFilter';
import EmployerForm from '../../components/EmployerForm/EmployerForm';
import './EmployerPanel.css';

const EmployerPanel = () => {
  const [employers, setEmployers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [editingEmployer, setEditingEmployer] = useState(null);
  const [statusFilter, setStatusFilter] = useState('active');
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    first_name: '',
    last_name: '',
    phone: '',
    company_name: '',
    position: '',
    is_active: true
  });

  useEffect(() => {
    loadEmployers();
  }, [statusFilter]);

  // Listen for backend online event
  useEffect(() => {
    const handleBackendOnline = () => {
      console.log('Backend is online, reloading employers...');
      loadEmployers();
    };

    window.addEventListener('backendOnline', handleBackendOnline);
    
    return () => {
      window.removeEventListener('backendOnline', handleBackendOnline);
    };
  }, []);

  const loadEmployers = async () => {
    setLoading(true);
    setError('');
    try {
      const response = await apiService.getEmployers(statusFilter);
      // API returns array directly, no need to look for data field
      setEmployers(response || []);
    } catch (err) {
      console.error('Error loading employers:', err);
      // Show more user-friendly error messages
      if (err.message.includes('Backend server') || err.message.includes('Cannot connect')) {
        setError('Backend server is not available. Please start the FastAPI backend server.');
      } else if (err.message.includes('Internal server error')) {
        setError('Backend server error. Please check if the server is running properly.');
      } else {
        setError('Error loading employers: ' + err.message);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (e) => {
    const { name, value, type } = e.target;
    let processedValue = value;
    
    // Handle boolean values for select
    if (name === 'is_active') {
      processedValue = value === 'true';
    }
    
    setFormData(prev => ({
      ...prev,
      [name]: processedValue
    }));
  };

  const handleStatusFilterChange = (e) => {
    setStatusFilter(e.target.value);
  };

  const resetForm = () => {
    setFormData({
      email: '',
      password: '',
      first_name: '',
      last_name: '',
      phone: '',
      company_name: '',
      position: '',
      is_active: true
    });
    setEditingEmployer(null);
    setShowForm(false);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const employerData = {}
      if (formData.email) employerData.email = formData.email;
      if (formData.is_active !== undefined) employerData.is_active = formData.is_active;
      if (formData.password) employerData.password = formData.password;

      const profile = {}
      if (formData.first_name) profile.first_name = formData.first_name;
      if (formData.last_name) profile.last_name = formData.last_name;
      if (formData.phone) profile.phone_number = formData.phone;
      if (formData.company_name) profile.company_name = formData.company_name;
      if (formData.position) profile.position = formData.position;
      if (Object.keys(profile).length > 0) employerData.profile = profile;

      console.log("EmployerData", employerData);
      
      if (editingEmployer) {
        await apiService.updateEmployer(editingEmployer.id, employerData);
      } else {
        await apiService.createEmployer(employerData);
      }
      
      resetForm();
      loadEmployers();
    } catch (err) {
      setError('Error saving: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = (employer) => {
    setEditingEmployer(employer);
    setFormData({
      email: employer.email,
      password: '',
      first_name: employer.profile?.first_name || '',
      last_name: employer.profile?.last_name || '',
      phone: employer.profile?.phone_number || '',
      company_name: employer.profile?.company_name || '',
      position: employer.profile?.position || '',
      is_active: employer.is_active
    });
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Are you sure you want to delete this employer?')) {
      return;
    }

    setLoading(true);
    try {
      await apiService.deleteEmployer(id);
      loadEmployers();
    } catch (err) {
      setError('Error deleting: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="employer-panel">
      <div className="panel-header">
        <div className="header-content">
          <h1>Employer Management</h1>
          <p>Create and manage employers</p>
        </div>
        <button 
          className="add-button"
          onClick={() => setShowForm(true)}
          disabled={loading}
        >
          <span>➕</span>
          Add Employer
        </button>
      </div>

      <StatusFilter
        value={statusFilter}
        onChange={handleStatusFilterChange}
        disabled={loading}
      />

      {error && (
        <div className="error-banner">
          <span>⚠️ {error}</span>
          <button onClick={loadEmployers} disabled={loading}>
            {loading ? 'Loading...' : 'Retry'}
          </button>
        </div>
      )}

      <div className="panel-content">
        {loading && !employers.length ? (
          <div className="loading-container">
            <div className="loading-spinner"></div>
            <p>Loading employers...</p>
          </div>
        ) : employers.length === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">👔</div>
            <h3>No Employers</h3>
            <p>Create the first employer to get started</p>
            <button 
              className="add-button"
              onClick={() => setShowForm(true)}
            >
              Add Employer
            </button>
          </div>
        ) : (
          <div className="employers-table">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Email</th>
                  <th>First Name</th>
                  <th>Last Name</th>
                  <th>Phone</th>
                  <th>Company</th>
                  <th>Position</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {employers.map((employer) => (
                  <tr key={employer.id}>
                    <td>{employer.id}</td>
                    <td>{employer.email}</td>
                    <td>{employer.profile?.first_name || '-'}</td>
                    <td>{employer.profile?.last_name || '-'}</td>
                    <td>{employer.profile?.phone_number || '-'}</td>
                    <td>{employer.profile?.company_name || '-'}</td>
                    <td>{employer.profile?.position || '-'}</td>
                    <td>
                      <div className="action-buttons">
                        <button 
                          className="edit-button"
                          onClick={() => handleEdit(employer)}
                          disabled={loading}
                        >
                          ✏️
                        </button>
                        <button 
                          className="delete-button"
                          onClick={() => handleDelete(employer.id)}
                          disabled={loading}
                        >
                          🗑️
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {showForm && (
        <EmployerForm
          formData={formData}
          editingEmployer={editingEmployer}
          loading={loading}
          onChange={handleInputChange}
          onSubmit={handleSubmit}
          onCancel={resetForm}
        />
      )}
    </div>
  );
};

export default EmployerPanel; 