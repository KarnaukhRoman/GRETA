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
          change: `+${allStats.admins.active}`,
          changeType: 'positive',
          icon: '👑',
          color: '#FF9500',
          path: '/admins'
        },
        {
          id: 'teachers',
          title: 'Teachers',
          count: allStats.users.total,
          change: `+${allStats.users.active}`,
          changeType: 'positive',
          icon: '👨‍🏫',
          color: '#007AFF',
          path: '/users'
        },
        {
          id: 'students',
          title: 'Students',
          count: allStats.students.total,
          change: `+${allStats.students.active}`,
          changeType: 'positive',
          icon: '👨‍🎓',
          color: '#34C759',
          path: '/students'
        },
        {
          id: 'employers',
          title: 'Employers',
          count: allStats.employers.total,
          change: `+${allStats.employers.active}`,
          changeType: 'positive',
          icon: '🏢',
          color: '#5856D6',
          path: '/employers'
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
          change: '+0',
          changeType: 'positive',
          icon: '👑',
          color: '#FF9500',
          path: '/admins'
        },
        {
          id: 'teachers',
          title: 'Teachers',
          count: 0,
          change: '+0',
          changeType: 'positive',
          icon: '👨‍🏫',
          color: '#007AFF',
          path: '/users'
        },
        {
          id: 'students',
          title: 'Students',
          count: 0,
          change: '+0',
          changeType: 'positive',
          icon: '👨‍🎓',
          color: '#34C759',
          path: '/students'
        },
        {
          id: 'employers',
          title: 'Employers',
          count: 0,
          change: '+0',
          changeType: 'positive',
          icon: '🏢',
          color: '#5856D6',
          path: '/employers'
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
          >
            <div className="stat-header">
              <div 
                className="stat-icon"
                style={{ backgroundColor: stat.color }}
              >
                {stat.icon}
              </div>
              <div className="stat-change">
                <span className={`change-indicator ${stat.changeType}`}>
                  {stat.change}
                </span>
              </div>
            </div>
            <div className="stat-content">
              <h3 className="stat-title">{stat.title}</h3>
              <p className="stat-count">{stat.count}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default Dashboard; 