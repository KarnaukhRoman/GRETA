import React from 'react';
import { useNavigate } from 'react-router-dom';
import './Dashboard.css';

const Dashboard = () => {
  const navigate = useNavigate();

  // Mock data - в реальном приложении это будет загружаться с API
  const stats = [
    {
      id: 'admins',
      title: 'Administrators',
      count: 5,
      change: '+2',
      changeType: 'positive',
      icon: '👑',
      color: '#FF9500',
      path: '/admins'
    },
    {
      id: 'teachers',
      title: 'Teachers',
      count: 24,
      change: '+3',
      changeType: 'positive',
      icon: '👨‍🏫',
      color: '#007AFF',
      path: '/users'
    },
    {
      id: 'students',
      title: 'Students',
      count: 156,
      change: '+12',
      changeType: 'positive',
      icon: '👨‍🎓',
      color: '#34C759',
      path: '/students'
    },
    {
      id: 'employers',
      title: 'Employers',
      count: 18,
      change: '+1',
      changeType: 'positive',
      icon: '🏢',
      color: '#5856D6',
      path: '/employers'
    }
  ];

  const handleStatCardClick = (path) => {
    navigate(path);
  };

  return (
    <div className="dashboard">
      {/* Welcome Section */}
      <div className="welcome-section">
        <div className="welcome-content">
          <h2 className="welcome-title">Welcome back, Admin!</h2>
          <p className="welcome-subtitle">
            Here's what's happening with your GRETA system today.
          </p>
        </div>
        <div className="welcome-actions">
          <button className="action-btn secondary">
            <span className="btn-icon">📊</span>
            View Reports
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