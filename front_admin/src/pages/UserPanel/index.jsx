import React, { useState, useEffect } from 'react';
import apiService from '../../services/api';
import StatusFilter from '../../components/StatusFilter';
import UserForm from '../../components/UserForm/UserForm';
import './UserPanel.css';

const UserPanel = () => {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [editingUser, setEditingUser] = useState(null);
  const [statusFilter, setStatusFilter] = useState('active');
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    first_name: '',
    last_name: '',
    phone: '',
    is_active: true
  });

  useEffect(() => {
    loadUsers();
  }, [statusFilter]);

  // Listen for backend online event
  useEffect(() => {
    const handleBackendOnline = () => {
      console.log('Backend is online, reloading users...');
      loadUsers();
    };

    window.addEventListener('backendOnline', handleBackendOnline);
    
    return () => {
      window.removeEventListener('backendOnline', handleBackendOnline);
    };
  }, []);

  const loadUsers = async () => {
    setLoading(true);
    setError('');
    console.log('Loading users with status filter:', statusFilter);
    
    try {
      const response = await apiService.getUsers(statusFilter);
      console.log('Users response:', response);
      console.log('First user structure:', response?.[0]);
      // API returns array directly, no need to look for data field
      setUsers(response || []);
    } catch (err) {
      console.error('Error loading users:', err);
      // Show more user-friendly error messages
      if (err.message.includes('Backend server') || err.message.includes('Cannot connect')) {
        setError('Backend server is not available. Please start the FastAPI backend server.');
      } else if (err.message.includes('Internal server error')) {
        setError('Backend server error. Please check if the server is running properly.');
      } else {
        setError('Error loading users: ' + err.message);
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
      is_active: true
    });
    setEditingUser(null);
    setShowForm(false);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      // // Prepare data for sending
      // const userData = {
      //   email: formData.email,
      //   is_active: formData.is_active
      // };

      // // Add password only if specified
      // if (formData.password) {
      //   userData.password = formData.password;
      // }

      // // Add user profile
      // if (formData.first_name || formData.last_name || formData.phone) {
      //   userData.profile = {
      //     first_name: formData.first_name,
      //     last_name: formData.last_name,
      //     phone_number: formData.phone
      //   };
      // }
      const userData = {}
      if (formData.email) userData.email = formData.email;
      if (formData.is_active !== undefined) userData.is_active = formData.is_active;
      if (formData.password) userData.password = formData.password;

      const profile = {}
      if (formData.first_name) profile.first_name = formData.first_name;
      if (formData.last_name) profile.last_name = formData.last_name;
      if (formData.phone) profile.phone_number = formData.phone;
      if (Object.keys(profile).length > 0) userData.profile = profile;

      console.log("UpdateUser", userData);
      
      
      if (editingUser) {
        await apiService.updateUser(editingUser.id, userData);
      } else {
        await apiService.createUser(userData);
      }
      
      resetForm();
      loadUsers();
    } catch (err) {
      setError('Error saving: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = (user) => {
    setEditingUser(user);
    setFormData({
      email: user.email,
      password: '',
      first_name: user.profile?.first_name || '',
      last_name: user.profile?.last_name || '',
      phone: user.profile?.phone_number || '',
      is_active: user.is_active
    });
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Are you sure you want to delete this user?')) {
      return;
    }

    setLoading(true);
    try {
      await apiService.deleteUser(id);
      loadUsers();
    } catch (err) {
      setError('Error deleting: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="user-panel">
      <div className="panel-header">
        <div className="header-content">
          <h1>User Management</h1>
          <p>Create and manage system users</p>
        </div>
        <button 
          className="add-button"
          onClick={() => setShowForm(true)}
          disabled={loading}
        >
          <span>➕</span>
          Add User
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
          <button onClick={loadUsers} disabled={loading}>
            {loading ? 'Loading...' : 'Retry'}
          </button>
        </div>
      )}

      <div className="panel-content">
        {loading && !users.length ? (
          <div className="loading-container">
            <div className="loading-spinner"></div>
            <p>Loading users...</p>
          </div>
        ) : users.length === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">👥</div>
            <h3>No Users</h3>
            <p>Create the first user to get started</p>
            <button 
              className="add-button"
              onClick={() => setShowForm(true)}
            >
              Add User
            </button>
          </div>
        ) : (
          <div className="users-table">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Email</th>
                  <th>First Name</th>
                  <th>Last Name</th>
                  <th>Phone</th>
                  <th>Status</th>
                  <th>Created At</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {users.map((user) => (
                  <tr key={user.id}>
                    <td>{user.id}</td>
                    <td>{user.email}</td>
                    <td>{user.profile?.first_name || '-'}</td>
                    <td>{user.profile?.last_name || '-'}</td>
                    <td>{user.profile?.phone_number || '-'}</td>
                    <td>
                      <span className={`status-badge ${user.is_active ? 'active' : 'inactive'}`}>
                        {user.is_active ? 'Active' : 'Inactive'}
                      </span>
                    </td>
                    <td>{user.profile?.created_at ? new Date(user.profile.created_at).toLocaleDateString('en-US') : '-'}</td>
                    <td>
                      <div className="action-buttons">
                        <button 
                          className="edit-button"
                          onClick={() => handleEdit(user)}
                          disabled={loading}
                        >
                          ✏️
                        </button>
                        <button 
                          className="delete-button"
                          onClick={() => handleDelete(user.id)}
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
        <UserForm
          formData={formData}
          editingUser={editingUser}
          loading={loading}
          onChange={handleInputChange}
          onSubmit={handleSubmit}
          onCancel={resetForm}
        />
      )}
    </div>
  );
};

export default UserPanel; 