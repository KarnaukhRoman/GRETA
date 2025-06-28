import React, { useState, useEffect } from 'react';
import apiService from '../../services/api';
import StatusFilter from '../../components/StatusFilter';
import AdminForm from '../../components/AdminForm/AdminForm';
import './AdminPanel.css';

const AdminPanel = () => {
  const [admins, setAdmins] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [editingAdmin, setEditingAdmin] = useState(null);
  const [statusFilter, setStatusFilter] = useState('active');
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    first_name: '',
    last_name: '',
    phone: '',
    is_super_admin: false,
    is_active: true
  });

  useEffect(() => {
    loadAdmins();
  }, [statusFilter]);

  // Listen for backend online event
  useEffect(() => {
    const handleBackendOnline = () => {
      console.log('Backend is online, reloading admins...');
      loadAdmins();
    };

    window.addEventListener('backendOnline', handleBackendOnline);
    
    return () => {
      window.removeEventListener('backendOnline', handleBackendOnline);
    };
  }, []);

  const loadAdmins = async () => {
    setLoading(true);
    setError('');
    try {
      const response = await apiService.getAdmins(statusFilter);
      // API returns array directly, no need to look for data field
      setAdmins(response || []);
    } catch (err) {
      console.error('Error loading admins:', err);
      // Show more user-friendly error messages
      if (err.message.includes('Backend server') || err.message.includes('Cannot connect')) {
        setError('Backend server is not available. Please start the FastAPI backend server.');
      } else if (err.message.includes('Internal server error')) {
        setError('Backend server error. Please check if the server is running properly.');
      } else {
        setError('Error loading administrators: ' + err.message);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    let processedValue = value;
    
    // Handle boolean values for select and checkbox
    if (name === 'is_active') {
      processedValue = value === 'true';
    } else if (type === 'checkbox') {
      processedValue = checked;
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
      is_super_admin: false,
      is_active: true
    });
    setEditingAdmin(null);
    setShowForm(false);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      // const adminData = {}
      // if (formData.email) adminData.email = formData.email;
      // if (formData.is_active !== undefined) adminData.is_active = formData.is_active;
      // if (formData.password) adminData.password = formData.password;
      // if (formData.is_super_admin !== undefined) adminData.is_super_admin = formData.is_super_admin;

      // const profile = {}
      // if (formData.first_name) profile.first_name = formData.first_name;
      // if (formData.last_name) profile.last_name = formData.last_name;
      // if (formData.phone) profile.phone_number = formData.phone;
      // if (Object.keys(profile).length > 0) adminData.profile = profile;

      console.log("AdminData", formData);
      
      if (editingAdmin) {
        await apiService.updateAdmin(editingAdmin.id, formData);
      } else {
        await apiService.createAdmin(formData);
      }
      
      resetForm();
      loadAdmins();
    } catch (err) {
      setError('Error saving: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = (admin) => {
    setEditingAdmin(admin);
    setFormData({
      email: admin.email,
      password: '',
      first_name: admin.first_name || '',
      last_name: admin.last_name || '',
      phone: admin.phone_number || '',
      is_super_admin: admin.is_super_admin || false,
      is_active: admin.is_active
    });
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Are you sure you want to delete this administrator?')) {
      return;
    }

    setLoading(true);
    try {
      await apiService.deleteAdmin(id);
      loadAdmins();
    } catch (err) {
      setError('Error deleting: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="admin-panel">
      <div className="panel-header">
        <div className="header-content">
          <h1>Administrator Management</h1>
          <p>Create and manage system administrators</p>
        </div>
        <button 
          className="add-button"
          onClick={() => setShowForm(true)}
          disabled={loading}
        >
          <span>➕</span>
          Add Administrator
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
          <button onClick={loadAdmins} disabled={loading}>
            {loading ? 'Loading...' : 'Retry'}
          </button>
        </div>
      )}

      <div className="panel-content">
        {loading && !admins.length ? (
          <div className="loading-container">
            <div className="loading-spinner"></div>
            <p>Loading administrators...</p>
          </div>
        ) : admins.length === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">👨‍💼</div>
            <h3>No Administrators</h3>
            <p>Create the first administrator to get started</p>
            <button 
              className="add-button"
              onClick={() => setShowForm(true)}
            >
              Add Administrator
            </button>
          </div>
        ) : (
          <div className="admins-table">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Email</th>
                  <th>First Name</th>
                  <th>Last Name</th>
                  {/* <th>Phone</th> */}
                  <th>Type</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {admins.map((admin) => (
                  <tr key={admin.id}>
                    <td>{admin.id}</td>
                    <td>{admin.email}</td>
                    <td>{admin.first_name || '-'}</td>
                    <td>{admin.last_name || '-'}</td>
                    {/* <td>{admin.phone_number || '-'}</td> */}
                    <td>
                      <span className={`admin-type ${admin.is_super_admin ? 'super' : 'regular'}`}>
                        {admin.is_super_admin ? 'Super Admin' : 'Administrator'}
                      </span>
                    </td>
                    <td>
                      <div className="action-buttons">
                        <button 
                          className="edit-button"
                          onClick={() => handleEdit(admin)}
                          disabled={loading}
                        >
                          ✏️
                        </button>
                        <button 
                          className="delete-button"
                          onClick={() => handleDelete(admin.id)}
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
        <AdminForm
          formData={formData}
          editingAdmin={editingAdmin}
          loading={loading}
          onChange={handleInputChange}
          onSubmit={handleSubmit}
          onCancel={resetForm}
        />
      )}
    </div>
  );
};

export default AdminPanel; 