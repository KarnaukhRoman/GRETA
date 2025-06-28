import React from 'react';
import { NavLink } from 'react-router-dom';
import './Layout.css';

const Sidebar = ({ isOpen, onLogout }) => {
  const menuItems = [
    {
      path: '/dashboard',
      icon: '📊',
      label: 'Dashboard',
      description: 'System overview'
    },
    {
      path: '/users',
      icon: '👥',
      label: 'Users',
      description: 'Manage system users'
    },
    {
      path: '/students',
      icon: '👨‍🎓',
      label: 'Students',
      description: 'Student management'
    },
    {
      path: '/employers',
      icon: '👔',
      label: 'Employers',
      description: 'Employer management'
    },
    {
      path: '/admins',
      icon: '👨‍💼',
      label: 'Administrators',
      description: 'Admin management'
    }
  ];

  return (
    <aside className={`sidebar ${isOpen ? 'open' : 'closed'}`}>
      <div className="sidebar-header">
        <div className="logo-container">
          <img 
            src="/greta-logo@2x.png" 
            alt="GRETA Logo" 
            className="sidebar-logo"
          />
          {/* <h2 className="sidebar-title">GRETA Admin</h2> */}
        </div>
      </div>

      <nav className="sidebar-nav">
        <ul className="nav-list">
          {menuItems.map((item) => (
            <li key={item.path} className="nav-item">
              <NavLink
                to={item.path}
                className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
                title={item.description}
              >
                <span className="nav-icon">{item.icon}</span>
                <span className="nav-label">{item.label}</span>
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>
    </aside>
  );
};

export default Sidebar; 