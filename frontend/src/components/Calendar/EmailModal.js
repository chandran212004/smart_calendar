import React, { useState } from 'react';
import axios from 'axios';
import { useAuth } from '../../contexts/AuthContext';
import { toast } from 'react-toastify';

const EmailModal = ({ event, onClose }) => {
  const { API_BASE_URL } = useAuth();
  const [emailData, setEmailData] = useState({
    email_type: 'invitation',
    language: 'en',
    custom_message: ''
  });
  const [generatedEmail, setGeneratedEmail] = useState(null);
  const [editableSubject, setEditableSubject] = useState('');
  const [editableContent, setEditableContent] = useState('');
  const [isEditing, setIsEditing] = useState(false);
  const [loading, setLoading] = useState(false);
  const [sending, setSending] = useState(false);

  const handleChange = (e) => {
    setEmailData({
      ...emailData,
      [e.target.name]: e.target.value
    });
  };

  const handleGenerateEmail = async () => {
    setLoading(true);
    try {
      const response = await axios.post(`${API_BASE_URL}/api/emails/generate`, {
        event_id: event.id,
        ...emailData
      });
      
      setGeneratedEmail(response.data);
      setEditableSubject(response.data.subject);
      setEditableContent(response.data.content);
      setIsEditing(false);
      toast.success('Email generated successfully!');
    } catch (error) {
      console.error('Failed to generate email:', error);
      toast.error('Failed to generate email');
    } finally {
      setLoading(false);
    }
  };

  const handleSendEmail = async () => {
    setSending(true);
    try {
      await axios.post(`${API_BASE_URL}/api/emails/send-custom`, {
        recipient_email: event.attendees[0],
        subject: editableSubject,
        content: editableContent,
        email_type: emailData.email_type
      });
      
      toast.success('Email sent successfully!');
      onClose();
    } catch (error) {
      console.error('Failed to send email:', error);
      toast.error('Failed to send email');
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div className="relative top-10 mx-auto p-5 border w-full max-w-4xl shadow-lg rounded-md bg-white">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-lg font-medium text-gray-900">
            Generate AI Email for: {event?.title}
          </h3>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Email Configuration */}
          <div className="space-y-4">
            <h4 className="text-md font-medium text-gray-900">Email Configuration</h4>
            
            <div>
              <label className="block text-sm font-medium text-gray-700">Email Type</label>
              <select
                name="email_type"
                value={emailData.email_type}
                onChange={handleChange}
                className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-primary-500 focus:border-primary-500"
              >
                <option value="invitation">Invitation</option>
                <option value="reminder">Reminder</option>
                <option value="follow_up">Follow-up</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700">Language</label>
              <select
                name="language"
                value={emailData.language}
                onChange={handleChange}
                className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-primary-500 focus:border-primary-500"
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
              <label className="block text-sm font-medium text-gray-700">Custom Message (Optional)</label>
              <textarea
                name="custom_message"
                rows={4}
                value={emailData.custom_message}
                onChange={handleChange}
                placeholder="Add any custom message or special instructions..."
                className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-primary-500 focus:border-primary-500"
              />
            </div>

            <div className="bg-gray-50 p-4 rounded-md">
              <h5 className="text-sm font-medium text-gray-900 mb-2">Event Details</h5>
              <div className="text-sm text-gray-600 space-y-1">
                <p><strong>Title:</strong> {event?.title}</p>
                <p><strong>Date:</strong> {new Date(event?.start).toLocaleDateString()}</p>
                <p><strong>Time:</strong> {new Date(event?.start).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: true })} - {new Date(event?.end).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: true })}</p>
                {event?.location && <p><strong>Location:</strong> {event.location}</p>}
                {event?.attendees?.length > 0 && (
                  <p><strong>Attendees:</strong> {event.attendees.join(', ')}</p>
                )}
              </div>
            </div>

            <div className="flex space-x-2">
              <button
                onClick={handleGenerateEmail}
                disabled={loading}
                className="flex-1 bg-primary-600 hover:bg-primary-700 disabled:opacity-50 text-white px-4 py-2 rounded-md"
              >
                {loading ? 'Generating...' : 'Generate Email'}
              </button>
            </div>
          </div>

          {/* Generated Email Preview */}
          <div className="space-y-4">
            <h4 className="text-md font-medium text-gray-900">Email Preview</h4>
            
            {generatedEmail ? (
              <div className="space-y-4">
                <div className="flex justify-between items-center mb-2">
                  <h4 className="text-md font-medium text-gray-900">Email Preview</h4>
                  <button
                    onClick={() => setIsEditing(!isEditing)}
                    className="text-sm text-blue-600 hover:text-blue-800"
                  >
                    {isEditing ? '✓ Done Editing' : '✏️ Edit'}
                  </button>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700">Subject</label>
                  {isEditing ? (
                    <input
                      type="text"
                      value={editableSubject}
                      onChange={(e) => setEditableSubject(e.target.value)}
                      className="mt-1 w-full p-3 border border-blue-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  ) : (
                    <div className="mt-1 p-3 bg-gray-50 border border-gray-300 rounded-md">
                      {editableSubject}
                    </div>
                  )}
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700">Content</label>
                  {isEditing ? (
                    <textarea
                      value={editableContent}
                      onChange={(e) => setEditableContent(e.target.value)}
                      rows={15}
                      className="mt-1 w-full p-3 border border-blue-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 font-mono text-sm"
                    />
                  ) : (
                    <div 
                      className="mt-1 p-3 bg-gray-50 border border-gray-300 rounded-md max-h-96 overflow-y-auto whitespace-pre-wrap"
                    >
                      {editableContent}
                    </div>
                  )}
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700">Recipients</label>
                  <div className="mt-1 p-3 bg-gray-50 border border-gray-300 rounded-md">
                    {event?.attendees?.length > 0 ? (
                      <div className="flex flex-wrap gap-2">
                        {event.attendees.map((email, index) => (
                          <span
                            key={index}
                            className="inline-flex items-center px-2 py-1 rounded-full text-xs bg-primary-100 text-primary-800"
                          >
                            {email}
                          </span>
                        ))}
                      </div>
                    ) : (
                      <span className="text-gray-500">No attendees added</span>
                    )}
                  </div>
                </div>

                <div className="flex space-x-2">
                  <button
                    onClick={handleSendEmail}
                    disabled={sending || !event?.attendees?.length}
                    className="flex-1 bg-green-600 hover:bg-green-700 disabled:opacity-50 text-white px-4 py-2 rounded-md"
                  >
                    {sending ? 'Sending...' : 'Send Email'}
                  </button>
                  <button
                    onClick={handleGenerateEmail}
                    disabled={loading}
                    className="bg-gray-600 hover:bg-gray-700 disabled:opacity-50 text-white px-4 py-2 rounded-md"
                  >
                    Regenerate
                  </button>
                </div>
              </div>
            ) : (
              <div className="flex items-center justify-center h-64 bg-gray-50 border-2 border-dashed border-gray-300 rounded-md">
                <div className="text-center">
                  <svg className="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                  </svg>
                  <p className="mt-2 text-sm text-gray-600">
                    Click "Generate Email" to create AI-powered email content
                  </p>
                </div>
              </div>
            )}
          </div>
        </div>

        <div className="flex justify-end mt-6 pt-4 border-t">
          <button
            onClick={onClose}
            className="bg-gray-300 hover:bg-gray-400 text-gray-700 px-4 py-2 rounded-md"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};

export default EmailModal;
