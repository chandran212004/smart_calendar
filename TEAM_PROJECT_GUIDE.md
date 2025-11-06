# Smart Calendar - Complete Project Flow Guide for Team

## 🎯 Project Overview

**Smart Calendar** is a full-stack web application that allows users to:
- Create and manage calendar events
- Generate AI-powered emails in 6 languages (English, Tamil, Spanish, French, German, Italian)
- Send automated email invitations to attendees
- Sync events with Google Calendar

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    USER BROWSER                              │
│                 (React Frontend)                             │
│                   Port 3000                                  │
└────────────────────┬────────────────────────────────────────┘
                     │ HTTP Requests
                     ↓
┌─────────────────────────────────────────────────────────────┐
│                      NGINX                                   │
│               (Reverse Proxy)                                │
│                   Port 80                                    │
└────────┬───────────────────────────┬────────────────────────┘
         │                           │
         ↓                           ↓
┌──────────────────┐        ┌──────────────────────────────┐
│  BACKEND API     │        │     AI AGENT SERVICE         │
│  (FastAPI)       │───────→│     (FastAPI + Groq LLM)     │
│  Port 8000       │        │     Port 8001                │
└────────┬─────────┘        └──────────────────────────────┘
         │
         ↓
┌──────────────────┐
│   POSTGRESQL     │
│   DATABASE       │
│   Port 5432      │
└──────────────────┘
```

---

## 📂 Project Structure with Purpose

```
smart_calendar/
├── frontend/                    # React Application (User Interface)
│   ├── src/
│   │   ├── components/
│   │   │   ├── Calendar/
│   │   │   │   ├── Calendar.js          # Main calendar view & event management
│   │   │   │   ├── EventModal.js        # Create/Edit event form
│   │   │   │   └── EmailModal.js        # AI email generation interface
│   │   │   ├── AI/
│   │   │   │   └── AIEmailGeneration.js # Standalone email generation page
│   │   │   └── Auth/
│   │   │       ├── Login.js             # User login form
│   │   │       └── Register.js          # User registration form
│   │   ├── contexts/
│   │   │   └── AuthContext.js           # Authentication state management
│   │   ├── App.js                       # Main app component & routing
│   │   └── index.js                     # React app entry point
│   └── package.json                     # Frontend dependencies
│
├── backend/                     # FastAPI Backend (Business Logic & Database)
│   ├── routers/
│   │   ├── events.py            # Event CRUD operations (Create, Read, Update, Delete)
│   │   ├── emails.py            # Email generation & sending coordination
│   │   ├── google_calendar.py   # Google Calendar integration & OAuth
│   │   └── auth.py              # User authentication & JWT tokens
│   ├── services/
│   │   ├── email_service.py     # SMTP email sending functionality
│   │   └── google_calendar_service.py # Google Calendar API client
│   ├── models.py                # Database table definitions (SQLAlchemy)
│   ├── schemas.py               # API request/response models (Pydantic)
│   ├── database.py              # Database connection & session management
│   ├── auth.py                  # Authentication utilities & JWT handling
│   └── main.py                  # FastAPI app entry point & middleware
│
├── ai_agent/                    # AI Service (Email Generation)
│   ├── services/
│   │   └── ai_service.py        # Groq LLM integration & email generation logic
│   ├── routers/
│   │   └── ai_router.py         # AI service API endpoints
│   ├── schemas.py               # AI service request/response models
│   └── main.py                  # AI service entry point
│
├── nginx/
│   └── nginx.conf               # Reverse proxy configuration
│
├── docker-compose.yml           # Container orchestration & service definitions
├── .env                         # Environment variables (API keys, DB credentials)
└── README.md                    # Project documentation
```

---

## 🔄 Complete User Journey: Creating an Event

### **PHASE 1: Application Startup**

#### **1.1 Docker Services Start**
**File**: `docker-compose.yml`
**Lines 1-131**: Service definitions
```yaml
services:
  postgres:      # Database (Port 5432)
  backend:       # FastAPI Backend (Port 8000)
  ai_agent:      # AI Service (Port 8001)
  frontend:      # React App (Port 3000)
  nginx:         # Reverse Proxy (Port 80)
```

#### **1.2 Database Tables Created**
**File**: `backend/models.py`
**Lines 24-47**: Event table definition
```python
class Event(Base):
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    location = Column(String)
    event_type = Column(String, default="meeting")
    attendees = Column(JSON)  # List of email addresses
    owner_id = Column(Integer, ForeignKey("users.id"))
```

#### **1.3 React App Loads**
**File**: `frontend/src/index.js`
**Lines 1-10**: App initialization
```javascript
import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<App />);
```

**File**: `frontend/src/App.js`
**Lines 1-50**: Main app with routing
```javascript
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Calendar from './components/Calendar/Calendar';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Calendar />} />
        <Route path="/ai-email" element={<AIEmailGeneration />} />
      </Routes>
    </Router>
  );
}
```

---

### **PHASE 2: User Interaction - Calendar View**

#### **2.1 Calendar Component Loads**
**File**: `frontend/src/components/Calendar/Calendar.js`
**Lines 21-23**: Component initialization
```javascript
useEffect(() => {
  fetchEvents();  // Load existing events from database
}, []);
```

#### **2.2 Fetch Events from Backend**
**File**: `frontend/src/components/Calendar/Calendar.js`
**Lines 25-50**: fetchEvents function
```javascript
const fetchEvents = async () => {
  try {
    const response = await axios.get(`${API_BASE_URL}/api/events/`);  // L27
    const formattedEvents = response.data.map(event => ({
      id: event.id,
      title: event.title,
      start: event.start_time,
      end: event.end_time,
      backgroundColor: getEventColor(event.event_type),  // L33 - Apply colors
      borderColor: getEventColor(event.event_type),      // L34
      extendedProps: {
        description: event.description,
        location: event.location,
        event_type: event.event_type,
        attendees: event.attendees || []
      }
    }));
    setEvents(formattedEvents);  // L43 - Update calendar display
  } catch (error) {
    toast.error('Failed to load events');
  }
};
```

#### **2.3 Backend Handles Event Fetch**
**File**: `backend/routers/events.py`
**Lines 24-32**: read_events endpoint
```python
@router.get("/", response_model=List[EventResponse])
def read_events(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),           # L28 - Database session
    current_user: User = Depends(get_current_user)  # L29 - Authentication
):
    events = db.query(Event).filter(Event.owner_id == current_user.id).all()  # L31
    return events  # L32
```

#### **2.4 Database Session Management**
**File**: `backend/database.py`
**Lines 16-21**: get_db dependency
```python
def get_db():
    db = SessionLocal()  # L17 - Create database session
    try:
        yield db         # L19 - Provide session to endpoint
    finally:
        db.close()       # L21 - Clean up session
```

---

### **PHASE 3: User Creates New Event**

#### **3.1 User Clicks Calendar Date**
**File**: `frontend/src/components/Calendar/Calendar.js`
**Line 182**: FullCalendar dateClick binding
```javascript
<FullCalendar
  dateClick={handleDateClick}  // Trigger when user clicks date
  events={events}
/>
```

#### **3.2 Date Click Handler Executes**
**File**: `frontend/src/components/Calendar/Calendar.js`
**Lines 63-69**: handleDateClick function
```javascript
const handleDateClick = (arg) => {
  const clickedDate = new Date(arg.dateStr || arg.date);  // L65
  setSelectedDate(clickedDate);                           // L66 - Store clicked date
  setSelectedEvent(null);                                 // L67 - Clear selected event
  setShowEventModal(true);                               // L68 - Show event form
};
```

#### **3.3 EventModal Component Renders**
**File**: `frontend/src/components/Calendar/Calendar.js`
**Lines 197-207**: Conditional EventModal rendering
```javascript
{showEventModal && (
  <EventModal
    event={selectedEvent}        // L199 - null for new event
    selectedDate={selectedDate}  // L200 - clicked date
    onSave={handleEventSave}     // L201 - save callback
    onClose={() => setShowEventModal(false)}  // L204 - close callback
  />
)}
```

#### **3.4 EventModal Initializes Form**
**File**: `frontend/src/components/Calendar/EventModal.js`
**Lines 17-46**: useEffect initialization
```javascript
useEffect(() => {
  if (event) {
    // Edit mode - load existing event data
  } else if (selectedDate) {
    // Create mode - set default times
    const startTime = new Date(selectedDate);              // L34
    const endTime = new Date(selectedDate);                // L35
    endTime.setHours(startTime.getHours() + 1);          // L36 - Add 1 hour
    
    setFormData({
      ...formData,
      start_time: formatDateTimeLocal(startTime),         // L40
      end_time: formatDateTimeLocal(endTime)              // L41
    });
  }
}, [event, selectedDate]);
```

#### **3.5 Time Formatting for HTML Input**
**File**: `frontend/src/components/Calendar/EventModal.js`
**Lines 48-56**: formatDateTimeLocal function
```javascript
const formatDateTimeLocal = (date) => {
  const year = date.getFullYear();                        // L51
  const month = String(date.getMonth() + 1).padStart(2, '0');  // L52
  const day = String(date.getDate()).padStart(2, '0');         // L53
  const hours = String(date.getHours()).padStart(2, '0');      // L54
  const minutes = String(date.getMinutes()).padStart(2, '0');  // L55
  
  return `${year}-${month}-${day}T${hours}:${minutes}`;        // L57
};
```
**Result**: Converts Date object to "2025-11-06T09:00" format for datetime-local input

---

### **PHASE 4: Form Submission & Data Processing**

#### **4.1 User Submits Event Form**
**File**: `frontend/src/components/Calendar/EventModal.js`
**Lines 85-95**: handleSubmit function
```javascript
const handleSubmit = async (e) => {
  e.preventDefault();                                     // L86
  
  const eventData = {
    ...formData,                                         // L89
    start_time: convertToISO(formData.start_time),      // L90
    end_time: convertToISO(formData.end_time)           // L91
  };
  
  onSave(eventData);                                    // L95 - Call parent callback
};
```

#### **4.2 Time Conversion to Backend Format**
**File**: `frontend/src/components/Calendar/EventModal.js**
**Lines 97-113**: convertToISO function
```javascript
const convertToISO = (dateTimeLocal) => {
  if (!dateTimeLocal) return null;                      // L98
  
  const date = new Date(dateTimeLocal);                 // L100
  const offset = date.getTimezoneOffset() * 60000;      // L103
  const localDate = new Date(date.getTime() - offset);  // L106
  
  return localDate.toISOString();                       // L108
};
```
**Result**: Converts "2025-11-06T09:00" to "2025-11-06T09:00:00.000Z"

#### **4.3 Parent Component Handles Save**
**File**: `frontend/src/components/Calendar/Calendar.js`
**Lines 87-104**: handleEventSave function
```javascript
const handleEventSave = async (eventData) => {
  try {
    if (selectedEvent) {
      // Update existing event
      await axios.put(`${API_BASE_URL}/api/events/${selectedEvent.id}`, eventData);
    } else {
      // Create new event
      await axios.post(`${API_BASE_URL}/api/events/`, eventData);  // L95
      toast.success('Event created successfully!');               // L96
    }
    fetchEvents();                                               // L98 - Refresh calendar
    setShowEventModal(false);                                    // L99 - Close modal
  } catch (error) {
    toast.error('Failed to save event');
  }
};
```

---

### **PHASE 5: Backend Processing & Database Storage**

#### **5.1 Backend Receives Create Request**
**File**: `backend/routers/events.py`
**Lines 12-22**: create_event endpoint
```python
@router.post("/", response_model=EventResponse)
def create_event(
    event: EventCreate,                                  # L14 - Request validation
    db: Session = Depends(get_db),                      # L15 - Database session
    current_user: User = Depends(get_current_user)      # L16 - Authentication
):
    db_event = Event(**event.dict(), owner_id=current_user.id)  # L18 - Create model
    db.add(db_event)                                           # L19 - Add to session
    db.commit()                                                # L20 - Save to database
    db.refresh(db_event)                                       # L21 - Load generated ID
    return db_event                                            # L22 - Return to frontend
```

#### **5.2 Request Validation**
**File**: `backend/schemas.py`
**Lines 1-20**: EventCreate schema (example)
```python
from pydantic import BaseModel
from datetime import datetime

class EventCreate(BaseModel):
    title: str
    description: str = None
    start_time: datetime
    end_time: datetime
    location: str = None
    event_type: str = "meeting"
    attendees: List[str] = []
```

#### **5.3 Database Model**
**File**: `backend/models.py`
**Lines 24-47**: Event model (already shown above)
- Defines table structure
- Relationships with User model
- Automatic timestamps

---

### **PHASE 6: AI Email Generation Flow**

#### **6.1 User Clicks Generate Email**
**File**: `frontend/src/components/Calendar/EmailModal.js`
**Lines 27-46**: handleGenerateEmail function
```javascript
const handleGenerateEmail = async () => {
  setLoading(true);
  try {
    const response = await axios.post(`${API_BASE_URL}/api/emails/generate`, {
      event_id: event.id,                               // L31
      email_type: emailData.email_type,                 // L32 - invitation/reminder
      language: emailData.language,                     // L33 - en/ta/es/fr/de/it
      custom_message: emailData.custom_message          // L34
    });
    
    setGeneratedEmail(response.data);                   // L37 - Store generated email
    setEditableSubject(response.data.subject);          // L38
    setEditableContent(response.data.content);          // L39
    toast.success('Email generated successfully!');     // L41
  } catch (error) {
    toast.error('Failed to generate email');
  }
};
```

#### **6.2 Backend Email Generation Coordinator**
**File**: `backend/routers/emails.py`
**Lines 20-71**: generate_email endpoint
```python
@router.post("/generate", response_model=EmailResponse)
async def generate_email(
    request: EmailGenerationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Get event from database
    event = db.query(Event).filter(                     # L27
        Event.id == request.event_id,
        Event.owner_id == current_user.id
    ).first()
    
    # Prepare event data for AI
    event_data = {                                      # L34
        "title": event.title,
        "description": event.description,
        "start_time": event.start_time.isoformat(),
        "end_time": event.end_time.isoformat(),
        "location": event.location,
        "attendees": event.attendees or []
    }
    
    # Call AI agent service
    ai_response = requests.post(                        # L44
        f"{AI_AGENT_URL}/api/ai/generate-email",
        json={
            "event_data": event_data,
            "email_type": request.email_type,
            "language": request.language,
            "custom_message": request.custom_message
        }
    )
    
    return ai_response.json()                           # L54
```

#### **6.3 AI Agent Processes Request**
**File**: `ai_agent/services/ai_service.py`
**Lines 14-90**: generate_email method
```python
async def generate_email(
    self,
    event_data: Dict[str, Any],
    email_type: str,
    language: str = "en",
    custom_message: str = None,
    user_name: str = "Organizer"
) -> Dict[str, str]:
    
    # Format event datetime
    start_time = datetime.fromisoformat(event_data["start_time"])  # L24
    end_time = datetime.fromisoformat(event_data["end_time"])      # L25
    
    # Format times based on language
    if language == "ta":                                          # L27
        # Tamil time format: காலை 11:30 - காலை 12:30
        start_hour = start_time.strftime("%I:%M").lstrip('0')
        end_hour = end_time.strftime("%I:%M").lstrip('0')
        start_period = "காலை" if start_time.hour < 12 else "மாலை"
        end_period = "காலை" if end_time.hour < 12 else "மாலை"
        time_str = f"{start_period} {start_hour} - {end_period} {end_hour}"
    else:
        # English/other languages: 11:30 AM - 12:30 PM
        time_str = f"{start_time.strftime('%I:%M %p')} - {end_time.strftime('%I:%M %p')}"
    
    # Create language-specific prompt
    prompt = self._create_prompt(...)                             # L45
    
    # Call Groq LLM
    response = self.client.chat.completions.create(               # L47
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )
    
    # Extract and clean response
    result = self._extract_json(response.choices[0].message.content)  # L55
    result['content'] = self._clean_content(result['content'])        # L56
    
    return result  # {"subject": "...", "content": "..."}
```

#### **6.4 Context Detection for Smart Content**
**File**: `ai_agent/services/ai_service.py`
**Lines 114-147**: _analyze_event_context method
```python
def _analyze_event_context(self, title: str, description: str, location: str) -> str:
    text = f"{title} {description} {location}".lower()
    
    # Wedding/Marriage (highest priority)
    if any(word in text for word in ['marriage', 'wedding', 'திருமணம்']):  # L118
        return "Wedding/Marriage - Focus on celebration, dress formally"
    
    # Business meeting
    elif any(word in text for word in ['meeting', 'review', 'project']):   # L124
        return "Business meeting - Focus on agenda, preparation"
    
    # Temple/Religious
    elif any(word in text for word in ['temple', 'கோயில்', 'worship']):     # L127
        return "Religious/Spiritual visit - Focus on peaceful atmosphere"
    
    return "General event"                                                 # L130
```

---

### **PHASE 7: Email Sending Process**

#### **7.1 User Sends Generated Email**
**File**: `frontend/src/components/Calendar/EmailModal.js`
**Lines 48-66**: handleSendEmail function
```javascript
const handleSendEmail = async () => {
  setSending(true);
  try {
    await axios.post(`${API_BASE_URL}/api/emails/send-custom`, {
      subject: editableSubject,                         // L52
      content: editableContent,                         // L53
      recipients: event.attendees,                      // L54
      event_id: event.id                               // L55
    });
    
    toast.success('Email sent successfully!');          // L58
    onClose();                                         // L59 - Close modal
  } catch (error) {
    toast.error('Failed to send email');
  }
};
```

#### **7.2 Backend Email Sending Coordinator**
**File**: `backend/routers/emails.py`
**Lines 153-189**: send_custom_email endpoint
```python
@router.post("/send-custom")
async def send_custom_email(
    request: CustomEmailRequest,
    background_tasks: BackgroundTasks,                  # L156 - Non-blocking tasks
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Create email log for tracking
    email_log = EmailLog(                              # L161
        subject=request.subject,
        content=request.content,
        recipients=request.recipients,
        status="pending"
    )
    db.add(email_log)                                  # L168
    db.commit()                                        # L169
    
    # Send email in background (non-blocking)
    background_tasks.add_task(                         # L172
        send_email,
        email_log.id,
        request.subject,
        request.content,
        request.recipients
    )
    
    return {"message": "Email is being sent"}          # L180
```

#### **7.3 SMTP Email Service**
**File**: `backend/services/email_service.py`
**Lines 20-87**: send_email function
```python
def send_email(email_log_id: int, subject: str, content: str, recipients: List[str]):
    db = SessionLocal()
    email_log = db.query(EmailLog).filter(EmailLog.id == email_log_id).first()
    
    try:
        # Create email message
        msg = MIMEMultipart('alternative')              # L26
        msg['Subject'] = subject                        # L27
        msg['From'] = SMTP_USERNAME                     # L28
        msg['To'] = ', '.join(recipients)               # L29
        
        # Convert content to HTML
        html_content = content.replace('\n', '<br>')    # L32
        html_part = MIMEText(html_content, 'html')      # L33
        msg.attach(html_part)                          # L34
        
        # Send via SMTP
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:  # L36
            server.starttls()                          # L37
            server.login(SMTP_USERNAME, SMTP_PASSWORD)  # L38
            server.send_message(msg)                   # L39
        
        # Update status to sent
        email_log.status = "sent"                      # L41
        email_log.sent_at = datetime.utcnow()          # L42
        db.commit()                                    # L43
        
    except Exception as e:
        email_log.status = "failed"                    # L45
        db.commit()                                    # L46
```

---

## 🎯 Key Design Patterns & Team Learning Points

### **1. Separation of Concerns**
- **Frontend**: Only UI logic and state management
- **Backend**: Business logic, authentication, database operations
- **AI Agent**: Isolated AI processing (can be scaled independently)
- **Database**: Data persistence and relationships

### **2. React Component Communication**
- **Props**: Parent → Child data flow (Calendar → EventModal)
- **Callbacks**: Child → Parent communication (EventModal → Calendar)
- **State**: Local component state management
- **Context**: Global state (AuthContext for user authentication)

### **3. API Design Patterns**
- **RESTful endpoints**: GET /events, POST /events, PUT /events/{id}
- **Request validation**: Pydantic schemas ensure data integrity
- **Response models**: Consistent API responses
- **Error handling**: HTTP status codes and error messages

### **4. Database Patterns**
- **ORM**: SQLAlchemy for type-safe database operations
- **Relationships**: Foreign keys and SQLAlchemy relationships
- **Migrations**: Database schema versioning
- **Session management**: Dependency injection for database sessions

### **5. Authentication Flow**
- **JWT tokens**: Stateless authentication
- **Protected routes**: Middleware authentication checks
- **User context**: React context for authentication state

---

## 🔍 Common Team Questions & Answers

### **Q: How does the calendar get event colors?**
**A**: `Calendar.js` L52-61 `getEventColor()` maps `event_type` to colors, applied in L33-34 during `fetchEvents()`

### **Q: How does clicking a date open the form?**
**A**: FullCalendar `dateClick` prop → `handleDateClick()` L63-69 → `setShowEventModal(true)` → conditional rendering L197

### **Q: How does form data reach the database?**
**A**: EventModal `handleSubmit()` → `convertToISO()` → Calendar `handleEventSave()` → Backend `create_event()` → SQLAlchemy → PostgreSQL

### **Q: How does AI generate different languages?**
**A**: Backend forwards to AI Agent → `_create_prompt()` with language-specific templates → Groq LLM → `_clean_content()` → return JSON

### **Q: How are emails sent without blocking the user?**
**A**: FastAPI `BackgroundTasks` in `send_custom_email()` L172 → `send_email()` runs asynchronously → SMTP in background

---

## 📋 Team Development Workflow

### **1. Adding New Features**
1. **Frontend**: Add UI components in `components/`
2. **Backend**: Add API endpoints in `routers/`
3. **Database**: Update models in `models.py`
4. **AI**: Extend prompts in `ai_service.py`

### **2. Testing Strategy**
- **Frontend**: Component testing with React Testing Library
- **Backend**: API testing with FastAPI TestClient
- **Database**: SQLAlchemy model testing
- **Integration**: End-to-end testing with Playwright

### **3. Deployment Process**
1. **Development**: `docker-compose up -d`
2. **Testing**: Run test suites
3. **Production**: Deploy containers to cloud platform
4. **Monitoring**: Check logs and metrics

---

## 🚀 Getting Started for New Team Members

### **1. Setup Development Environment**
```bash
# Clone repository
git clone <repository-url>
cd smart_calendar

# Start all services
docker-compose up -d

# Access application
open http://localhost
```

### **2. Key Files to Understand First**
1. `Calendar.js` - Main user interface
2. `EventModal.js` - Event creation form
3. `events.py` - Backend API endpoints
4. `models.py` - Database structure
5. `ai_service.py` - AI email generation

### **3. Development Tools**
- **Frontend**: React DevTools browser extension
- **Backend**: FastAPI automatic docs at `/docs`
- **Database**: pgAdmin at `http://localhost:5050`
- **Logs**: `docker-compose logs <service-name>`

---

This guide provides your team with a complete understanding of how every piece fits together, from user clicks to database storage to AI-generated emails. Each team member can now trace any feature through the entire system using the exact file names and line numbers provided.
