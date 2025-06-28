import { useState, useEffect, useCallback } from 'react';

const useBackendStatus = () => {
  const [isOnline, setIsOnline] = useState(true);
  const [isChecking, setIsChecking] = useState(false);

  const checkBackendStatus = useCallback(async () => {
    setIsChecking(true);
    try {
      const response = await fetch('http://localhost:8000/health', {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      const wasOffline = !isOnline;
      setIsOnline(response.ok);
      
      // If backend just came back online, trigger a custom event
      if (response.ok && wasOffline) {
        window.dispatchEvent(new CustomEvent('backendOnline'));
      }
    } catch (error) {
      console.log('Backend health check failed:', error);
      setIsOnline(false);
    } finally {
      setIsChecking(false);
    }
  }, [isOnline]);

  useEffect(() => {
    checkBackendStatus();
    
    // Check every 10 seconds
    const interval = setInterval(checkBackendStatus, 10000);
    
    return () => clearInterval(interval);
  }, [checkBackendStatus]);

  return {
    isOnline,
    isChecking,
    checkBackendStatus
  };
};

export default useBackendStatus; 