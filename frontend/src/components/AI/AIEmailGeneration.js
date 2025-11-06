import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useAuth } from '../../contexts/AuthContext';

const AIEmailGeneration = () => {
  const { API_BASE_URL } = useAuth();
  const [loading, setLoading] = useState(false);
  const [events, setEvents] = useState([]);
  const [selectedEventId,  setSelectedEventId] = useState('');
  const [emailData, setEmailData] = useState({
    title: '',
    description: '',
    start_time: '',
    end_time: '',
    location: '',
    email_type: 'invitation',
    language: 'en',
    recipient_email: '',
    custom_message: ''
  });
  const [generatedEmail, setGeneratedEmail] = useState(null);
  const [editableSubject, setEditableSubject] = useState('');
  const [editableContent, setEditableContent] = useState('');
  const [isEditing, setIsEditing] = useState(false);
  const [error, setError] = useState('');

  // Fetch events on component mount
  useEffect(() => {
    fetchEvents();
  }, []);

  const fetchEvents = async () => {
    try {
      const token = localStorage.getItem('token');
      if (!token) return;

      const response = await axios.get(`${API_BASE_URL}/api/events/`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setEvents(response.data);
    } catch (err) {
      console.error('Failed to fetch events:', err);
    }
  };

  const handleEventSelect = (eventId) => {
    setSelectedEventId(eventId);
    const selectedEvent = events.find(event => event.id === parseInt(eventId));
    if (selectedEvent) {
      setEmailData({
        ...emailData,
        title: selectedEvent.title,
        description: selectedEvent.description || '',
        start_time: selectedEvent.start_time.slice(0, 16), // Format for datetime-local
        end_time: selectedEvent.end_time.slice(0, 16),
        location: selectedEvent.location || '',
        recipient_email: selectedEvent.attendees?.[0] || ''
      });
    }
  };

  const handleInputChange = (e) => {
    setEmailData({
      ...emailData,
      [e.target.name]: e.target.value
    });
  };

  const generateEmail = async () => {
    setLoading(true);
    setError('');
    
    try {
      const token = localStorage.getItem('token');
      if (!token) {
        setError('Please login first');
        setLoading(false);
        return;
      }

      // Prepare event data for AI agent
      const eventData = {
        title: emailData.title,
        description: emailData.description,
        start_time: emailData.start_time,
        end_time: emailData.end_time,
        location: emailData.location,
        event_type: 'meeting',
        attendees: [emailData.recipient_email]
      };

      // Call backend API which forwards to AI agent
      const response = await axios.post(`${API_BASE_URL}/api/emails/generate`, {
        event_id: selectedEventId,
        email_type: emailData.email_type,
        language: emailData.language,
        custom_message: emailData.custom_message
      }, {
        headers: { Authorization: `Bearer ${token}` }
      });

      setGeneratedEmail(response.data);
      setEditableSubject(response.data.subject);
      setEditableContent(response.data.content);
      setIsEditing(false);
    } catch (err) {
      setError('Failed to generate email: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  const sendEmail = async () => {
    if (!generatedEmail) return;
    
    setLoading(true);
    try {
      const token = localStorage.getItem('token');
      
      await axios.post(`${API_BASE_URL}/api/emails/send-custom`, {
        recipient_email: emailData.recipient_email,
        subject: editableSubject,
        content: editableContent,
        email_type: emailData.email_type
      }, {
        headers: { Authorization: `Bearer ${token}` }
      });
      
      alert('Email sent successfully!');
      setGeneratedEmail(null);
      setEmailData({
        title: '',
        description: '',
        start_time: '',
        end_time: '',
        location: '',
        email_type: 'invitation',
        recipient_email: '',
        custom_message: ''
      });
      setSelectedEventId('');
    } catch (err) {
      setError('Failed to send email: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white p-6 rounded-lg shadow-md">
      <h2 className="text-2xl font-bold mb-6 text-gray-800">🤖 AI Email Generation</h2>
      
      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
          {error}
        </div>
      )}

      {/* Event Selection */}
      <div className="mb-6">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Select Existing Event (Optional)
        </label>
        <select
          value={selectedEventId}
          onChange={(e) => handleEventSelect(e.target.value)}
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="">Create new event details</option>
          {events.map(event => (
            <option key={event.id} value={event.id}>
              {event.title} - {new Date(event.start_time).toLocaleDateString()}
            </option>
          ))}
        </select>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Event Title *
          </label>
          <input
            type="text"
            name="title"
            value={emailData.title}
            onChange={handleInputChange}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="Team Meeting"
            required
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Email Type
          </label>
          <select
            name="email_type"
            value={emailData.email_type}
            onChange={handleInputChange}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="invitation">Invitation</option>
            <option value="reminder">Reminder</option>
            <option value="follow_up">Follow Up</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Language
          </label>
          <select
            name="language"
            value={emailData.language}
            onChange={handleInputChange}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="en">English</option>
            <option value="es">Spanish</option>
            <option value="fr">French</option>
            <option value="de">German</option>
            <option value="it">Italian</option>
            <option value="ta">Tamil</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Start Time *
          </label>
          <input
            type="datetime-local"
            name="start_time"
            value={emailData.start_time}
            onChange={handleInputChange}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            required
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            End Time *
          </label>
          <input
            type="datetime-local"
            name="end_time"
            value={emailData.end_time}
            onChange={handleInputChange}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            required
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Location
          </label>
          <input
            type="text"
            name="location"
            value={emailData.location}
            onChange={handleInputChange}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="Conference Room A"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Recipient Email *
          </label>
          <input
            type="email"
            name="recipient_email"
            value={emailData.recipient_email}
            onChange={handleInputChange}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="john@example.com"
            required
          />
        </div>
      </div>

      <div className="mb-6">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Description
        </label>
        <textarea
          name="description"
          value={emailData.description}
          onChange={handleInputChange}
          rows="3"
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          placeholder="Weekly team sync to discuss project progress..."
        />
      </div>

      <div className="mb-6">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Custom Message (Optional)
        </label>
        <textarea
          name="custom_message"
          value={emailData.custom_message}
          onChange={handleInputChange}
          rows="2"
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          placeholder="Looking forward to seeing everyone..."
        />
      </div>

      <div className="flex gap-4 mb-6">
        <button
          onClick={generateEmail}
          disabled={loading || !emailData.title || !emailData.start_time || !emailData.end_time || !emailData.recipient_email}
          className="bg-blue-600 text-white px-6 py-2 rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed flex items-center gap-2"
        >
          {loading ? (
            <>
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
              Generating...
            </>
          ) : (
            <>
              🤖 Generate AI Email
            </>
          )}
        </button>

        {generatedEmail && (
          <button
            onClick={sendEmail}
            disabled={loading}
            className="bg-green-600 text-white px-6 py-2 rounded-md hover:bg-green-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
          >
            📧 Send Email
          </button>
        )}
      </div>

      {generatedEmail && (
        <div className="border border-gray-200 rounded-lg p-4 bg-gray-50">
          <div className="flex justify-between items-center mb-3">
            <h3 className="text-lg font-semibold text-gray-800">Generated Email:</h3>
            <button
              onClick={() => setIsEditing(!isEditing)}
              className="text-sm text-blue-600 hover:text-blue-800 font-medium"
            >
              {isEditing ? '✓ Done Editing' : '✏️ Edit Email'}
            </button>
          </div>
          
          <div className="mb-3">
            <strong className="text-gray-700">Subject:</strong>
            {isEditing ? (
              <input
                type="text"
                value={editableSubject}
                onChange={(e) => setEditableSubject(e.target.value)}
                className="w-full mt-1 p-2 border border-blue-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            ) : (
              <p className="text-gray-900 mt-1">{editableSubject}</p>
            )}
          </div>
          
          <div>
            <strong className="text-gray-700">Content:</strong>
            {isEditing ? (
              <textarea
                value={editableContent}
                onChange={(e) => setEditableContent(e.target.value)}
                rows={15}
                className="w-full mt-2 p-3 border border-blue-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 font-mono text-sm"
              />
            ) : (
              <div 
                className="mt-2 p-3 bg-white border rounded text-gray-900 whitespace-pre-wrap"
              >
                {editableContent}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default AIEmailGeneration;
