import React, { useEffect, useRef } from 'react';
import { useLocation } from 'react-router-dom';
import axios from 'axios';
import { useAuth } from '../../contexts/AuthContext';
import { toast } from 'react-toastify';

const GoogleAuthCallback = () => {
  const location = useLocation();
  const { API_BASE_URL } = useAuth();
  const hasProcessed = useRef(false);

  useEffect(() => {
    const handleCallback = async () => {
      // Prevent duplicate processing
      if (hasProcessed.current) {
        console.log('[DEBUG] Callback already processed, skipping...');
        return;
      }
      hasProcessed.current = true;

      const urlParams = new URLSearchParams(location.search);
      const code = urlParams.get('code');
      const state = urlParams.get('state');
      const error = urlParams.get('error');

      console.log('[DEBUG] Processing callback - Code:', code ? 'present' : 'missing', 'State:', state);

      if (error) {
        toast.error('Google Calendar connection was cancelled or failed');
        window.close();
        return;
      }

      if (code && state) {
        try {
          console.log('[DEBUG] Sending callback request to backend...');
          const token = localStorage.getItem('token');
          const response = await axios.post(`${API_BASE_URL}/api/google-calendar/auth/callback`, {
            code,
            state
          }, {
            headers: { Authorization: `Bearer ${token}` }
          });
          
          console.log('[DEBUG] Callback successful:', response.data);
          
          // Notify parent window of success
          if (window.opener) {
            window.opener.postMessage({ 
              type: 'GOOGLE_CALENDAR_CONNECTED', 
              success: true 
            }, window.location.origin);
          }
          
          // Close the popup window after a short delay
          setTimeout(() => {
            window.close();
          }, 1000);
          
        } catch (error) {
          console.error('Failed to process callback:', error);
          
          // Notify parent window of failure
          if (window.opener) {
            window.opener.postMessage({ 
              type: 'GOOGLE_CALENDAR_CONNECTED', 
              success: false,
              error: error.message 
            }, window.location.origin);
          }
          
          setTimeout(() => {
            window.close();
          }, 1000);
        }
      }
    };

    handleCallback();
  }, [location, API_BASE_URL]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="text-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
        <h2 className="text-lg font-medium text-gray-900">Connecting to Google Calendar...</h2>
        <p className="text-gray-500 mt-2">Please wait while we complete the connection.</p>
        <p className="text-sm text-gray-400 mt-4">This window will close automatically.</p>
      </div>
    </div>
  );
};

export default GoogleAuthCallback;
