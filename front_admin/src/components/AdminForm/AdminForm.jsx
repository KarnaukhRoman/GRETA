import React from 'react';

const AdminForm = ({ formData, editingAdmin, loading, onChange, onSubmit, onCancel }) => (
  <div className="admin-form-overlay">
    <div className="admin-form">
      <div className="form-header">
        <h3>{editingAdmin ? 'Edit Administrator' : 'Add Administrator'}</h3>
        <button className="close-button" onClick={onCancel}>✕</button>
      </div>
      
      <form onSubmit={onSubmit}>
        <div className="form-group">
          <label htmlFor="email">Email *</label>
          <input
            type="email"
            id="email"
            name="email"
            value={formData.email}
            onChange={onChange}
            required
            disabled={loading}
          />
        </div>

        <div className="form-group">
          <label htmlFor="password">
            {editingAdmin ? 'New password (leave empty if you don\'t want to change)' : 'Password *'}
          </label>
          <input
            type="password"
            id="password"
            name="password"
            value={formData.password}
            onChange={onChange}
            required={!editingAdmin}
            disabled={loading}
          />
        </div>

        <div className="form-row">
          <div className="form-group">
            <label htmlFor="first_name">First Name</label>
            <input
              type="text"
              id="first_name"
              name="first_name"
              value={formData.first_name}
              onChange={onChange}
              disabled={loading}
            />
          </div>

          <div className="form-group">
            <label htmlFor="last_name">Last Name</label>
            <input
              type="text"
              id="last_name"
              name="last_name"
              value={formData.last_name}
              onChange={onChange}
              disabled={loading}
            />
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="phone">Phone</label>
          <input
            type="tel"
            id="phone"
            name="phone"
            value={formData.phone}
            onChange={onChange}
            disabled={loading}
          />
        </div>

        <div className="form-group checkbox-group">
          <label className="checkbox-label">
            <input
              type="checkbox"
              name="is_super_admin"
              checked={formData.is_super_admin}
              onChange={onChange}
              disabled={loading}
            />
            <span className="checkmark"></span>
            Super Administrator
          </label>
        </div>

        <div className="form-group">
          <label htmlFor="is_active">Status</label>
          <select
            id="is_active"
            name="is_active"
            value={formData.is_active}
            onChange={onChange}
            disabled={loading}
          >
            <option value={true}>Active</option>
            <option value={false}>Inactive</option>
          </select>
        </div>

        <div className="form-actions">
          <button 
            type="button" 
            className="cancel-button"
            onClick={onCancel}
            disabled={loading}
          >
            Cancel
          </button>
          <button 
            type="submit" 
            className="save-button"
            disabled={loading}
          >
            {loading ? 'Saving...' : (editingAdmin ? 'Update' : 'Create')}
          </button>
        </div>
      </form>
    </div>
  </div>
);

export default AdminForm; 