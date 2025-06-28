import React, { useState } from 'react';
import Header from './Header';
import Sidebar from './Sidebar';
import './Layout.css';

const Layout = ({ children, onLogout }) => {
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const handleToggleSidebar = () => {
    setSidebarOpen(!sidebarOpen);
  };

  return (
    <div className="layout">
      <Sidebar 
        isOpen={sidebarOpen}
        onLogout={onLogout}
      />
      
      <div className="main-content">
        <Header onToggleSidebar={handleToggleSidebar} onLogout={onLogout} />
        
        <main className="content">
          {children}
        </main>
      </div>
    </div>
  );
};

export default Layout; 