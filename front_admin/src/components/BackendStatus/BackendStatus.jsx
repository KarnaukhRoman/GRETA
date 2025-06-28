import React, { useState, useEffect } from 'react';
import useBackendStatus from '../../hooks/useBackendStatus';
import './BackendStatus.css';

const BackendStatus = () => {
  const { isOnline, isChecking, checkBackendStatus } = useBackendStatus();
  const [showSuccess, setShowSuccess] = useState(false);
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    // Показываем уведомление только когда бэкенд недоступен
    setIsVisible(!isOnline);
    
    const handleBackendOnline = () => {
      setShowSuccess(true);
      // Скрываем через 3 секунды
      setTimeout(() => {
        setShowSuccess(false);
        setIsVisible(false);
      }, 3000);
    };

    window.addEventListener('backendOnline', handleBackendOnline);
    
    return () => {
      window.removeEventListener('backendOnline', handleBackendOnline);
    };
  }, [isOnline]);

  if (!isVisible && !showSuccess) {
    return null;
  }

  return (
    <div className={`backend-status ${showSuccess ? 'online' : 'offline'} ${!isVisible ? 'hidden' : ''}`}>
      <div className="status-content">
        <div className="status-icon">
          {showSuccess ? '✅' : '⚠️'}
        </div>
        <div className="status-text">
          <h3>
            {showSuccess ? 'Backend Server Connected!' : 'Backend Server Unavailable'}
          </h3>
          <p>
            {showSuccess 
              ? 'The backend server is now available. You can now use all features.' 
              : 'Please make sure the FastAPI backend is started on http://localhost:8000'
            }
          </p>
        </div>
        {!showSuccess && (
          <button 
            className="retry-button"
            onClick={checkBackendStatus}
            disabled={isChecking}
          >
            {isChecking ? 'Checking...' : 'Retry Connection'}
          </button>
        )}
      </div>
    </div>
  );
};

export default BackendStatus; 