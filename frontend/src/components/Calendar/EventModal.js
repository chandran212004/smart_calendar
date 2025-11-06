import React, { useState, useEffect } from 'react';

const EventModal = ({ event, selectedDate, onSave, onDelete, onClose, onGenerateEmail, onSyncToGoogle }) => {
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    start_time: '',
    end_time: '',
    location: '',
    event_type: 'meeting',
    attendees: [],
    is_all_day: false,
    timezone: 'UTC'
  });
  const [attendeeInput, setAttendeeInput] = useState('');

  useEffect(() => {
    if (event) {
      // Edit mode - preserve exact times from event
      const startDate = event.start ? new Date(event.start) : new Date();
      const endDate = event.end ? new Date(event.end) : new Date(startDate.getTime() + 3600000); // +1 hour only if no end
      
      setFormData({
        title: event.title || '',
        description: event.description || '',
        start_time: formatDateTimeLocal(startDate),
        end_time: formatDateTimeLocal(endDate),
        location: event.location || '',
        event_type: event.event_type || 'meeting',
        attendees: event.attendees || [],
        is_all_day: false,
        timezone: 'UTC'
      });
    } else if (selectedDate) {
      // Create mode - only set default +1 hour if user hasn't set end time yet
      const startTime = new Date(selectedDate);
      const endTime = new Date(selectedDate);
      endTime.setHours(startTime.getHours() + 1);

      setFormData({
        ...formData,
        start_time: formatDateTimeLocal(startTime),
        end_time: formatDateTimeLocal(endTime)
      });
    }
  }, [event, selectedDate]);

  const formatDateTimeLocal = (date) => {
    if (!date) return '';
    const d = new Date(date);
    // Don't adjust timezone - use local time as-is
    const year = d.getFullYear();
    const month = String(d.getMonth() + 1).padStart(2, '0');
    const day = String(d.getDate()).padStart(2, '0');
    const hours = String(d.getHours()).padStart(2, '0');
    const minutes = String(d.getMinutes()).padStart(2, '0');
    return `${year}-${month}-${day}T${hours}:${minutes}`;
  };

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData({
      ...formData,
      [name]: type === 'checkbox' ? checked : value
    });
  };

  const handleAddAttendee = () => {
    if (attendeeInput && !formData.attendees.includes(attendeeInput)) {
      setFormData({
        ...formData,
        attendees: [...formData.attendees, attendeeInput]
      });
      setAttendeeInput('');
    }
  };

  const handleRemoveAttendee = (email) => {
    setFormData({
      ...formData,
      attendees: formData.attendees.filter(attendee => attendee !== email)
    });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    
    // Convert datetime-local to ISO without timezone shift
    // datetime-local format: "2025-11-13T05:30"
    // We need to append local timezone offset to preserve the time
    const convertToISO = (dateTimeLocal) => {
      if (!dateTimeLocal) return null;
      
      // Parse the datetime-local value
      const date = new Date(dateTimeLocal);
      
      // Get timezone offset in minutes and convert to milliseconds
      const offset = date.getTimezoneOffset() * 60000;
      
      // Adjust for timezone to get the correct UTC time
      const localDate = new Date(date.getTime() - offset);
      
      return localDate.toISOString();
    };
    
    const eventData = {
      ...formData,
      start_time: convertToISO(formData.start_time),
      end_time: convertToISO(formData.end_time)
    };

    onSave(eventData);
  };

  const handleDelete = () => {
    if (window.confirm('Are you sure you want to delete this event?')) {
      onDelete(event.id);
    }
  };

  return (
    <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div className="relative top-20 mx-auto p-5 border w-full max-w-2xl shadow-lg rounded-md bg-white">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-lg font-medium text-gray-900">
            {event ? 'Edit Event' : 'Create New Event'}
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

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">Title</label>
            <input
              type="text"
              name="title"
              required
              value={formData.title}
              onChange={handleChange}
              className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-primary-500 focus:border-primary-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Description</label>
            <textarea
              name="description"
              rows={3}
              value={formData.description}
              onChange={handleChange}
              className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-primary-500 focus:border-primary-500"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">Start Time</label>
              <input
                type="datetime-local"
                name="start_time"
                required
                value={formData.start_time}
                onChange={handleChange}
                className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-primary-500 focus:border-primary-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">End Time</label>
              <input
                type="datetime-local"
                name="end_time"
                required
                value={formData.end_time}
                onChange={handleChange}
                className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-primary-500 focus:border-primary-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Location</label>
            <input
              type="text"
              name="location"
              value={formData.location}
              onChange={handleChange}
              className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-primary-500 focus:border-primary-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Event Type</label>
            <select
              name="event_type"
              value={formData.event_type}
              onChange={handleChange}
              className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-primary-500 focus:border-primary-500"
            >
              <option value="meeting">Meeting</option>
              <option value="conference">Conference</option>
              <option value="deadline">Deadline</option>
              <option value="personal">Personal</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Attendees</label>
            <div className="mt-1 flex">
              <input
                type="email"
                value={attendeeInput}
                onChange={(e) => setAttendeeInput(e.target.value)}
                placeholder="Enter email address"
                className="flex-1 border border-gray-300 rounded-l-md px-3 py-2 focus:outline-none focus:ring-primary-500 focus:border-primary-500"
              />
              <button
                type="button"
                onClick={handleAddAttendee}
                className="bg-primary-600 hover:bg-primary-700 text-white px-4 py-2 rounded-r-md"
              >
                Add
              </button>
            </div>
            {formData.attendees.length > 0 && (
              <div className="mt-2 flex flex-wrap gap-2">
                {formData.attendees.map((email, index) => (
                  <span
                    key={index}
                    className="inline-flex items-center px-3 py-1 rounded-full text-sm bg-primary-100 text-primary-800"
                  >
                    {email}
                    <button
                      type="button"
                      onClick={() => handleRemoveAttendee(email)}
                      className="ml-2 text-primary-600 hover:text-primary-800"
                    >
                      ×
                    </button>
                  </span>
                ))}
              </div>
            )}
          </div>

          <div className="flex justify-between pt-4">
            <div className="flex space-x-2">
              {event && (
                <>
                  <button
                    type="button"
                    onClick={handleDelete}
                    className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-md"
                  >
                    Delete
                  </button>
                  <button
                    type="button"
                    onClick={() => onGenerateEmail(event)}
                    className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-md"
                  >
                    Generate Email
                  </button>
                  <button
                    type="button"
                    onClick={() => onSyncToGoogle(event)}
                    className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md flex items-center"
                  >
                    <svg className="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M4 2a1 1 0 011 1v2.101a7.002 7.002 0 0111.601 2.566 1 1 0 11-1.885.666A5.002 5.002 0 005.999 7H9a1 1 0 010 2H4a1 1 0 01-1-1V3a1 1 0 011-1zm.008 9.057a1 1 0 011.276.61A5.002 5.002 0 0014.001 13H11a1 1 0 110-2h5a1 1 0 011 1v5a1 1 0 11-2 0v-2.101a7.002 7.002 0 01-11.601-2.566 1 1 0 01.61-1.276z" clipRule="evenodd" />
                    </svg>
                    Sync to Google
                  </button>
                </>
              )}
            </div>
            <div className="flex space-x-2">
              <button
                type="button"
                onClick={onClose}
                className="bg-gray-300 hover:bg-gray-400 text-gray-700 px-4 py-2 rounded-md"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="bg-primary-600 hover:bg-primary-700 text-white px-4 py-2 rounded-md"
              >
                {event ? 'Update' : 'Create'}
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
};

export default EventModal;
