import React from 'react';

const StudentForm = ({ formData, editingStudent, loading, onChange, onSubmit, onCancel }) => (
  <div className="student-form-overlay">
    <div className="student-form">
      <div className="form-header">
        <h3>{editingStudent ? 'Edit Student' : 'Add Student'}</h3>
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
            {editingStudent ? 'New password (leave empty if you don\'t want to change)' : 'Password *'}
          </label>
          <input
            type="password"
            id="password"
            name="password"
            value={formData.password}
            onChange={onChange}
            required={!editingStudent}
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

        <div className="form-row">
          <div className="form-group">
            <label htmlFor="student_id">Student ID</label>
            <input
              type="text"
              id="student_id"
              name="student_id"
              value={formData.student_id}
              onChange={onChange}
              disabled={loading}
            />
          </div>

          <div className="form-group">
            <label htmlFor="group">Group</label>
            <input
              type="text"
              id="group"
              name="group"
              value={formData.group}
              onChange={onChange}
              disabled={loading}
            />
          </div>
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
            {loading ? 'Saving...' : (editingStudent ? 'Update' : 'Create')}
          </button>
        </div>
      </form>
    </div>
  </div>
);

export default StudentForm; 