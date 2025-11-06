import React, { useState, useEffect } from 'react';
import FullCalendar from '@fullcalendar/react';
import dayGridPlugin from '@fullcalendar/daygrid';
import timeGridPlugin from '@fullcalendar/timegrid';
import interactionPlugin from '@fullcalendar/interaction';
import axios from 'axios';
import { useAuth } from '../../contexts/AuthContext';
import { toast } from 'react-toastify';
import EventModal from './EventModal';
import EmailModal from './EmailModal';

const Calendar = () => {
  const { API_BASE_URL } = useAuth();
  const [events, setEvents] = useState([]);
  const [showEventModal, setShowEventModal] = useState(false);
  const [showEmailModal, setShowEmailModal] = useState(false);
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [selectedDate, setSelectedDate] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchEvents();
  }, []);

  const fetchEvents = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/events/`);
      const formattedEvents = response.data.map(event => ({
        id: event.id,
        title: event.title,
        start: event.start_time,
        end: event.end_time,
        backgroundColor: getEventColor(event.event_type),
        borderColor: getEventColor(event.event_type),
        extendedProps: {
          description: event.description,
          location: event.location,
          event_type: event.event_type,
          attendees: event.attendees || [],
          owner_id: event.owner_id
        }
      }));
      setEvents(formattedEvents);
    } catch (error) {
      console.error('Failed to fetch events:', error);
      toast.error('Failed to load events');
    } finally {
      setLoading(false);
    }
  };

  const getEventColor = (eventType) => {
    const colors = {
      meeting: '#3b82f6',
      conference: '#10b981',
      deadline: '#ef4444',
      personal: '#8b5cf6',
      default: '#6b7280'
    };
    return colors[eventType] || colors.default;
  };

  const handleDateClick = (arg) => {
    // Create a new date in local timezone to avoid UTC conversion issues
    const clickedDate = new Date(arg.dateStr || arg.date);
    setSelectedDate(clickedDate);
    setSelectedEvent(null);
    setShowEventModal(true);
  };

  const handleEventClick = (clickInfo) => {
    const event = clickInfo.event;
    setSelectedEvent({
      id: event.id,
      title: event.title,
      start: event.start,
      end: event.end,
      description: event.extendedProps.description,
      location: event.extendedProps.location,
      event_type: event.extendedProps.event_type,
      attendees: event.extendedProps.attendees
    });
    setSelectedDate(null);
    setShowEventModal(true);
  };

  const handleEventSave = async (eventData) => {
    try {
      if (selectedEvent) {
        // Update existing event
        await axios.put(`${API_BASE_URL}/api/events/${selectedEvent.id}`, eventData);
        toast.success('Event updated successfully!');
      } else {
        // Create new event
        await axios.post(`${API_BASE_URL}/api/events/`, eventData);
        toast.success('Event created successfully!');
      }
      fetchEvents();
      setShowEventModal(false);
    } catch (error) {
      console.error('Failed to save event:', error);
      toast.error('Failed to save event');
    }
  };

  const handleEventDelete = async (eventId) => {
    try {
      await axios.delete(`${API_BASE_URL}/api/events/${eventId}`);
      toast.success('Event deleted successfully!');
      fetchEvents();
      setShowEventModal(false);
    } catch (error) {
      console.error('Failed to delete event:', error);
      toast.error('Failed to delete event');
    }
  };

  const handleGenerateEmail = (event) => {
    setSelectedEvent(event);
    setShowEmailModal(true);
  };

  const handleSyncToGoogle = async (event) => {
    try {
      console.log('[DEBUG] Syncing event to Google Calendar:', event);
      const response = await axios.post(
        `${API_BASE_URL}/api/google-calendar/sync-event/${event.id}`,
        { calendar_id: 'primary' }
      );
      console.log('[DEBUG] Sync response:', response.data);
      toast.success('Event synced to Google Calendar successfully!');
      fetchEvents(); // Refresh events to show google_event_id
    } catch (error) {
      console.error('[ERROR] Failed to sync event:', error);
      if (error.response?.status === 404 && error.response?.data?.detail?.includes('not connected')) {
        toast.error('Please connect Google Calendar first');
      } else {
        toast.error('Failed to sync event to Google Calendar');
      }
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Calendar</h1>
        <button
          onClick={() => {
            setSelectedEvent(null);
            setSelectedDate(new Date());
            setShowEventModal(true);
          }}
          className="bg-primary-600 hover:bg-primary-700 text-white px-4 py-2 rounded-md font-medium transition-colors"
        >
          Create Event
        </button>
      </div>

      <div className="bg-white shadow rounded-lg p-6">
        <FullCalendar
          plugins={[dayGridPlugin, timeGridPlugin, interactionPlugin]}
          headerToolbar={{
            left: 'prev,next today',
            center: 'title',
            right: 'dayGridMonth,timeGridWeek,timeGridDay'
          }}
          initialView="dayGridMonth"
          editable={true}
          selectable={true}
          selectMirror={true}
          dayMaxEvents={true}
          weekends={true}
          events={events}
          dateClick={handleDateClick}
          eventClick={handleEventClick}
          height="auto"
          eventDisplay="block"
          displayEventTime={true}
          eventTimeFormat={{
            hour: 'numeric',
            minute: '2-digit',
            omitZeroMinute: false,
            meridiem: 'short'
          }}
        />
      </div>

      {/* Event Modal */}
      {showEventModal && (
        <EventModal
          event={selectedEvent}
          selectedDate={selectedDate}
          onSave={handleEventSave}
          onDelete={handleEventDelete}
          onClose={() => setShowEventModal(false)}
          onGenerateEmail={handleGenerateEmail}
          onSyncToGoogle={handleSyncToGoogle}
        />
      )}

      {/* Email Modal */}
      {showEmailModal && (
        <EmailModal
          event={selectedEvent}
          onClose={() => setShowEmailModal(false)}
        />
      )}
    </div>
  );
};

export default Calendar;
