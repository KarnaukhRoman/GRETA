import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import apiService from '../../services/api';
import './Dashboard.css';

const Dashboard = () => {
  const navigate = useNavigate();
  const [stats, setStats] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    try {
      setLoading(true);
      setError('');
      
      const allStats = await apiService.getAllStats();
      
      const statsData = [
        {
          id: 'admins',
          title: 'Administrators',
          count: allStats.admins.total,
          active: allStats.admins.active,
          inactive: allStats.admins.inactive,
          icon: '👑',
          color: '#FF9500',
          bgColor: '#FFF3E0',
          path: '/admins',
          description: 'System administrators'
        },
        {
          id: 'teachers',
          title: 'Teachers',
          count: allStats.users.total,
          active: allStats.users.active,
          inactive: allStats.users.inactive,
          icon: '👨‍🏫',
          color: '#007AFF',
          bgColor: '#E3F2FD',
          path: '/users',
          description: 'Teaching staff'
        },
        {
          id: 'students',
          title: 'Students',
          count: allStats.students.total,
          active: allStats.students.active,
          inactive: allStats.students.inactive,
          icon: '👨‍🎓',
          color: '#34C759',
          bgColor: '#E8F5E8',
          path: '/students',
          description: 'Enrolled students'
        },
        {
          id: 'employers',
          title: 'Employers',
          count: allStats.employers.total,
          active: allStats.employers.active,
          inactive: allStats.employers.inactive,
          icon: '🏢',
          color: '#5856D6',
          bgColor: '#F3F0FF',
          path: '/employers',
          description: 'Partner companies'
        }
      ];
      
      setStats(statsData);
    } catch (err) {
      console.error('Error loading stats:', err);
      setError('Failed to load statistics. Please try again.');
      
      // Fallback to mock data if API fails
      setStats([
        {
          id: 'admins',
          title: 'Administrators',
          count: 0,
          active: 0,
          inactive: 0,
          icon: '👑',
          color: '#FF9500',
          bgColor: '#FFF3E0',
          path: '/admins',
          description: 'System administrators'
        },
        {
          id: 'teachers',
          title: 'Teachers',
          count: 0,
          active: 0,
          inactive: 0,
          icon: '👨‍🏫',
          color: '#007AFF',
          bgColor: '#E3F2FD',
          path: '/users',
          description: 'Teaching staff'
        },
        {
          id: 'students',
          title: 'Students',
          count: 0,
          active: 0,
          inactive: 0,
          icon: '👨‍🎓',
          color: '#34C759',
          bgColor: '#E8F5E8',
          path: '/students',
          description: 'Enrolled students'
        },
        {
          id: 'employers',
          title: 'Employers',
          count: 0,
          active: 0,
          inactive: 0,
          icon: '🏢',
          color: '#5856D6',
          bgColor: '#F3F0FF',
          path: '/employers',
          description: 'Partner companies'
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleStatCardClick = (path) => {
    navigate(path);
  };

  if (loading) {
    return (
      <div className="dashboard">
        <div className="welcome-section">
          <div className="welcome-content">
            <h2 className="welcome-title">Loading Dashboard...</h2>
            <p className="welcome-subtitle">Please wait while we fetch the latest statistics.</p>
          </div>
        </div>
        <div className="stats-grid">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="stat-card">
              <div className="stat-header">
                <div className="stat-icon" style={{ backgroundColor: '#e0e0e0' }}>
                  <div style={{ width: '24px', height: '24px', backgroundColor: '#ccc', borderRadius: '4px' }}></div>
                </div>
              </div>
              <div className="stat-content">
                <h3 className="stat-title" style={{ backgroundColor: '#e0e0e0', height: '14px', borderRadius: '4px' }}></h3>
                <p className="stat-count" style={{ backgroundColor: '#e0e0e0', height: '32px', borderRadius: '4px' }}></p>
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="dashboard">
      {/* Welcome Section */}
      <div className="welcome-section">
        <div className="welcome-content">
          <h2 className="welcome-title">Welcome back, Admin!</h2>
          <p className="welcome-subtitle">
            Here's what's happening with your GRETA system today.
          </p>
          {error && (
            <div style={{ 
              background: 'rgba(255, 255, 255, 0.2)', 
              padding: '8px 12px', 
              borderRadius: '6px', 
              marginTop: '8px',
              fontSize: '14px'
            }}>
              ⚠️ {error}
              <button 
                onClick={loadStats}
                style={{
                  background: 'rgba(255, 255, 255, 0.3)',
                  border: 'none',
                  color: 'white',
                  padding: '4px 8px',
                  borderRadius: '4px',
                  marginLeft: '8px',
                  cursor: 'pointer'
                }}
              >
                Retry
              </button>
            </div>
          )}
        </div>
        <div className="welcome-actions">
          <button className="action-btn secondary" onClick={loadStats}>
            <span className="btn-icon">🔄</span>
            Refresh Stats
          </button>
        </div>
      </div>

      {/* Statistics Cards */}
      <div className="stats-grid">
        {stats.map((stat) => (
          <div 
            key={stat.id} 
            className="stat-card clickable"
            onClick={() => handleStatCardClick(stat.path)}
            title={`Click to view ${stat.title}`}
            style={{ background: stat.bgColor }}
          >
            <div className="stat-header">
              <div 
                className="stat-icon"
                style={{ backgroundColor: stat.color }}
              >
                {stat.icon}
              </div>
              <div className="stat-count-header">{stat.count}</div>
            </div>
            <div className="stat-content">
              <h3 className="stat-title">{stat.title}</h3>
              <p className="stat-description">{stat.description}</p>
              
              <div className="stat-details">
                <div className="stat-detail">
                  <span className="detail-label">Active:</span>
                  <span className="detail-value active">{stat.active}</span>
                </div>
                <div className="stat-detail">
                  <span className="detail-label">Inactive:</span>
                  <span className="detail-value inactive">{stat.inactive}</span>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default Dashboard; 