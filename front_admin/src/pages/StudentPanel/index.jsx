import React, { useState, useEffect } from 'react';
import apiService from '../../services/api';
import StatusFilter from '../../components/StatusFilter';
import StudentForm from '../../components/StudentForm/StudentForm';
import './StudentPanel.css';

const StudentPanel = () => {
  const [students, setStudents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [editingStudent, setEditingStudent] = useState(null);
  const [statusFilter, setStatusFilter] = useState('active');
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    first_name: '',
    last_name: '',
    phone: '',
    student_id: '',
    group: '',
    is_active: true
  });

  useEffect(() => {
    loadStudents();
  }, [statusFilter]);

  // Listen for backend online event
  useEffect(() => {
    const handleBackendOnline = () => {
      console.log('Backend is online, reloading students...');
      loadStudents();
    };

    window.addEventListener('backendOnline', handleBackendOnline);
    
    return () => {
      window.removeEventListener('backendOnline', handleBackendOnline);
    };
  }, []);

  const loadStudents = async () => {
    setLoading(true);
    setError('');
    try {
      const response = await apiService.getStudents(statusFilter);
      // API returns array directly, no need to look for data field
      console.log(response);
      
      setStudents(response || []);
    } catch (err) {
      console.error('Error loading students:', err);
      // Show more user-friendly error messages
      if (err.message.includes('Backend server') || err.message.includes('Cannot connect')) {
        setError('Backend server is not available. Please start the FastAPI backend server.');
      } else if (err.message.includes('Internal server error')) {
        setError('Backend server error. Please check if the server is running properly.');
      } else {
        setError('Error loading students: ' + err.message);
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
      student_id: '',
      group: '',
      is_active: true
    });
    setEditingStudent(null);
    setShowForm(false);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {

      const studentData = {}
      if (formData.email) studentData.email = formData.email;
      if (formData.is_active !== undefined) studentData.is_active = formData.is_active;
      if (formData.password) studentData.password = formData.password;

      const profile = {}
      if (formData.first_name) profile.first_name = formData.first_name;
      if (formData.last_name) profile.last_name = formData.last_name;
      if (formData.phone) profile.phone_number = formData.phone;
      if (Object.keys(profile).length > 0) studentData.profile = profile;

      console.log("StudentData", studentData);
      
      if (editingStudent) {
        await apiService.updateStudent(editingStudent.id, studentData);
      } else {
        await apiService.createStudent(studentData);
      }
      
      resetForm();
      loadStudents();
    } catch (err) {
      setError('Error saving: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = (student) => {
    setEditingStudent(student);
    setFormData({
      email: student.email,
      password: '',
      first_name: student.profile?.first_name || '',
      last_name: student.profile?.last_name || '',
      phone: student.profile?.phone_number || '',
      student_id: student.profile?.student_id || '',
      group: student.profile?.group || '',
      is_active: student.is_active
    });
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Are you sure you want to delete this student?')) {
      return;
    }

    setLoading(true);
    try {
      await apiService.deleteStudent(id);
      loadStudents();
    } catch (err) {
      setError('Error deleting: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="student-panel">
      <div className="panel-header">
        <div className="header-content">
          <h1>Student Management</h1>
          <p>Create and manage students</p>
        </div>
        <button 
          className="add-button"
          onClick={() => setShowForm(true)}
          disabled={loading}
        >
          <span>➕</span>
          Add Student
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
          <button onClick={loadStudents} disabled={loading}>
            {loading ? 'Loading...' : 'Retry'}
          </button>
        </div>
      )}

      <div className="panel-content">
        {loading && !students.length ? (
          <div className="loading-container">
            <div className="loading-spinner"></div>
            <p>Loading students...</p>
          </div>
        ) : students.length === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">👨‍🎓</div>
            <h3>No Students</h3>
            <p>Create the first student to get started</p>
            <button 
              className="add-button"
              onClick={() => setShowForm(true)}
            >
              Add Student
            </button>
          </div>
        ) : (
          <div className="students-table">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Email</th>
                  <th>First Name</th>
                  <th>Last Name</th>
                  <th>Phone</th>
                  <th>Student ID</th>
                  <th>Group</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {students.map((student) => (
                  <tr key={student.id}>
                    <td>{student.id}</td>
                    <td>{student.email}</td>
                    <td>{student.profile?.first_name || '-'}</td>
                    <td>{student.profile?.last_name || '-'}</td>
                    <td>{student.profile?.phone_number || '-'}</td>
                    <td>{student.profile?.student_id || '-'}</td>
                    <td>{student.group || '-'}</td>
                    <td>
                      <div className="action-buttons">
                        <button 
                          className="edit-button"
                          onClick={() => handleEdit(student)}
                          disabled={loading}
                        >
                          ✏️
                        </button>
                        <button 
                          className="delete-button"
                          onClick={() => handleDelete(student.id)}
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
        <StudentForm
          formData={formData}
          editingStudent={editingStudent}
          loading={loading}
          onChange={handleInputChange}
          onSubmit={handleSubmit}
          onCancel={resetForm}
        />
      )}
    </div>
  );
};

export default StudentPanel; 