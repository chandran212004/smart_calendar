import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useAuth } from '../../contexts/AuthContext';
import { toast } from 'react-toastify';

const GoogleCalendarSync = () => {
  const { API_BASE_URL } = useAuth();
  const [isConnected, setIsConnected] = useState(false);
  const [calendars, setCalendars] = useState([]);
  const [selectedCalendar, setSelectedCalendar] = useState('primary');
  const [loading, setLoading] = useState(false);
  const [syncing, setSyncing] = useState(false);

  useEffect(() => {
    checkConnectionStatus();
  }, []);

  const checkConnectionStatus = async () => {
    try {
      console.log('[DEBUG] Checking Google Calendar connection status...');
      const response = await axios.get(`${API_BASE_URL}/api/google-calendar/status`);
      console.log('[DEBUG] Connection status response:', response.data);
      
      setIsConnected(response.data.connected);
      
      if (response.data.connected) {
        console.log('[DEBUG] Connected! Fetching calendars...');
        fetchCalendars();
      } else {
        console.log('[DEBUG] Not connected yet');
      }
    } catch (error) {
      console.error('[ERROR] Failed to check connection status:', error);
    }
  };

  const fetchCalendars = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/google-calendar/calendars`);
      setCalendars(response.data.calendars);
    } catch (error) {
      console.error('Failed to fetch calendars:', error);
      toast.error('Failed to fetch Google calendars');
    }
  };

  const connectGoogleCalendar = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_BASE_URL}/api/google-calendar/auth/url`);
      
      // Listen for messages from the popup
      const handleMessage = (event) => {
        console.log('[DEBUG] Received postMessage:', event.data);
        
        // Verify the origin
        if (event.origin !== window.location.origin) {
          console.log('[DEBUG] Message from different origin, ignoring');
          return;
        }
        
        if (event.data.type === 'GOOGLE_CALENDAR_CONNECTED') {
          console.log('[DEBUG] Google Calendar connection message received!');
          window.removeEventListener('message', handleMessage);
          
          if (event.data.success) {
            console.log('[DEBUG] Connection successful! Showing toast and checking status...');
            toast.success('Google Calendar connected successfully!');
            setTimeout(() => {
              checkConnectionStatus();
            }, 500);
          } else {
            console.log('[DEBUG] Connection failed:', event.data.error);
            toast.error('Failed to connect Google Calendar');
          }
          setLoading(false);
        }
      };
      
      console.log('[DEBUG] Adding message listener for popup communication');
      window.addEventListener('message', handleMessage);
      
      // Open Google OAuth in a popup window
      const popup = window.open(
        response.data.authorization_url,
        'google-auth',
        'width=500,height=600,scrollbars=yes,resizable=yes'
      );

      // Fallback: Listen for the popup to close (in case postMessage fails)
      const checkClosed = setInterval(() => {
        if (popup && popup.closed) {
          console.log('[DEBUG] Popup closed, checking connection status as fallback...');
          clearInterval(checkClosed);
          window.removeEventListener('message', handleMessage);
          // Check if connection was successful
          setTimeout(() => {
            checkConnectionStatus();
            setLoading(false);
          }, 1000);
        }
      }, 1000);

    } catch (error) {
      console.error('Failed to get auth URL:', error);
      toast.error('Failed to connect to Google Calendar');
      setLoading(false);
    }
  };

  const disconnectGoogleCalendar = async () => {
    try {
      await axios.delete(`${API_BASE_URL}/api/google-calendar/disconnect`);
      setIsConnected(false);
      setCalendars([]);
      toast.success('Google Calendar disconnected successfully');
    } catch (error) {
      console.error('Failed to disconnect:', error);
      toast.error('Failed to disconnect Google Calendar');
    }
  };

  const importEvents = async () => {
    setSyncing(true);
    try {
      const response = await axios.get(
        `${API_BASE_URL}/api/google-calendar/import-events?calendar_id=${selectedCalendar}`
      );
      
      toast.success(response.data.message);
      
      // Refresh the calendar view if needed
      window.location.reload();
      
    } catch (error) {
      console.error('Failed to import events:', error);
      toast.error('Failed to import events from Google Calendar');
    } finally {
      setSyncing(false);
    }
  };

  const syncEventToGoogle = async (eventId) => {
    try {
      const response = await axios.post(
        `${API_BASE_URL}/api/google-calendar/sync-event/${eventId}?calendar_id=${selectedCalendar}`
      );
      
      if (response.data.status === 'synced') {
        toast.success('Event synced to Google Calendar successfully');
      } else {
        toast.error('Failed to sync event to Google Calendar');
      }
      
    } catch (error) {
      console.error('Failed to sync event:', error);
      toast.error('Failed to sync event to Google Calendar');
    }
  };

  return (
    <div className="bg-white shadow rounded-lg p-6">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center">
          <svg className="w-6 h-6 text-blue-600 mr-2" fill="currentColor" viewBox="0 0 24 24">
            <path d="M19 3h-1V1h-2v2H8V1H6v2H5c-1.11 0-1.99.9-1.99 2L3 19c0 1.1.89 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm0 16H5V8h14v11zM7 10h5v5H7z"/>
          </svg>
          <h3 className="text-lg font-medium text-gray-900">Google Calendar Integration</h3>
        </div>
        <div className="flex items-center">
          <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
            isConnected ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
          }`}>
            {isConnected ? 'Connected' : 'Not Connected'}
          </span>
        </div>
      </div>

      {!isConnected ? (
        <div className="text-center py-6">
          <svg className="mx-auto h-12 w-12 text-gray-400 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
          </svg>
          <h4 className="text-lg font-medium text-gray-900 mb-2">Connect Google Calendar</h4>
          <p className="text-gray-500 mb-4">
            Sync your events with Google Calendar to keep everything in sync across all your devices.
          </p>
          <button
            onClick={connectGoogleCalendar}
            disabled={loading}
            className="bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white px-4 py-2 rounded-md font-medium"
          >
            {loading ? 'Connecting...' : 'Connect Google Calendar'}
          </button>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="flex items-center justify-between p-4 bg-green-50 rounded-md">
            <div className="flex items-center">
              <svg className="w-5 h-5 text-green-600 mr-2" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
              </svg>
              <span className="text-green-800 font-medium">Google Calendar Connected</span>
            </div>
            <button
              onClick={disconnectGoogleCalendar}
              className="text-red-600 hover:text-red-800 text-sm font-medium"
            >
              Disconnect
            </button>
          </div>

          {calendars.length > 0 && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Select Calendar for Sync
              </label>
              <select
                value={selectedCalendar}
                onChange={(e) => setSelectedCalendar(e.target.value)}
                className="block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-blue-500 focus:border-blue-500"
              >
                {calendars.map((calendar) => (
                  <option key={calendar.id} value={calendar.id}>
                    {calendar.name} {calendar.primary && '(Primary)'}
                  </option>
                ))}
              </select>
            </div>
          )}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <button
              onClick={importEvents}
              disabled={syncing}
              className="flex items-center justify-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 disabled:opacity-50"
            >
              <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M9 19l3 3m0 0l3-3m-3 3V10" />
              </svg>
              {syncing ? 'Importing...' : 'Import from Google'}
            </button>

            <button
              onClick={() => window.location.reload()}
              className="flex items-center justify-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
            >
              <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
              Refresh Calendar
            </button>
          </div>

          <div className="bg-blue-50 p-4 rounded-md">
            <div className="flex">
              <svg className="w-5 h-5 text-blue-600 mr-2 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
              </svg>
              <div className="text-sm text-blue-800">
                <p className="font-medium mb-1">Sync Features:</p>
                <ul className="list-disc list-inside space-y-1">
                  <li>Import events from Google Calendar</li>
                  <li>Sync individual events to Google Calendar</li>
                  <li>Two-way synchronization support</li>
                  <li>Multiple calendar support</li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default GoogleCalendarSync;
