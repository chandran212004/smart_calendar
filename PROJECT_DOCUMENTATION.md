# Smart Calendar System - Professional Documentation

## Table of Contents
1. Project Overview
2. System Architecture
3. Features
4. Technology Stack
5. Installation Guide
6. User Guide
7. API Documentation
8. AI Email Generation
9. Google Calendar Integration
10. Multi-Language Support
11. Troubleshooting
12. Development
13. Security Considerations
14. Deployment
15. Changelog

---

## 1) Project Overview
Smart Calendar is an intelligent calendar application that lets users create/manage events, generate professional multi‑language emails using AI, and sync with Google Calendar.

Key capabilities:
- AI‑powered email generation (Invitation, Reminder, Follow‑up)
- Multi‑language support (English, Tamil, Spanish, French, German, Italian)
- Google Calendar sync via OAuth 2.0
- Clean React frontend with event CRUD, editing, attendees and email preview
- FastAPI backend, PostgreSQL database, Dockerized services

---

## 2) System Architecture
```
Frontend (React, Tailwind, FullCalendar)
   │ REST
Backend (FastAPI, SQLAlchemy, PostgreSQL)
   ├─ /api/events            # Event CRUD
   ├─ /api/emails            # Generate/Send email
   └─ /api/google-calendar   # Google sync
   │
AI Agent (Groq LLM) ← prompts/templates, JSON parsing, language rules
```
Core components:
- frontend/src/components/Calendar/{Calendar, EventModal, EmailModal}.js
- backend/routers/{events, emails, google_calendar}.py
- ai_agent/services/ai_service.py

---

## 3) Features
- Event management: create, edit, delete, attendees
- Email generation: rich, professional content; editable before sending
- Language rules: Tamil subject/name in English, body in natural Tamil, closing “Best regards,\nSmart Calendar System” in English
- Google Calendar sync: per‑event sync to selected calendar
- Robust time handling: preserves local times when creating/editing events

---

## 4) Technology Stack
- Frontend: React 18, TailwindCSS, FullCalendar, Axios, React‑Toastify
- Backend: FastAPI, Python 3.9+, SQLAlchemy, Pydantic, JWT
- AI: Groq LLM (via ai_agent), prompt engineering and JSON extraction
- DB: PostgreSQL
- DevOps: Docker, Docker Compose, optional Nginx

---

## 5) Installation Guide
Prerequisites: Docker Desktop, Git, Groq API Key, Google Cloud credentials (for Calendar).

Steps:
1. Clone repository
2. Create .env with DB, JWT, Google, SMTP, Groq variables
3. Start services: `docker-compose up -d`
4. Frontend: http://localhost:3000, Backend: http://localhost:8000, Docs: /docs

---

## 6) User Guide (Essentials)
- Create event: click a date → fill title, description, start/end time, location, attendees → Create
- Edit event: click event → modify → Update
- Generate email: open event → Generate Email → choose type/language → Generate → Edit (optional) → Send
- Sync to Google: open event → Sync to Google → choose calendar (if applicable)

---

## 7) API Documentation (Quick)
- POST /api/events/ — create
- GET /api/events/ — list
- PUT /api/events/{id} — update
- DELETE /api/events/{id} — delete
- POST /api/emails/generate — generate AI email
- POST /api/emails/send-custom — send email
- POST /api/google-calendar/sync-event/{event_id} — sync to Google

Details and request/response examples are implemented in the FastAPI OpenAPI at /docs.

---

## 8) AI Email Generation
- Model settings: temperature ~0.8, max_tokens ~2000
- Strict JSON output with `{"subject": "...", "content": "..."}`
- Parser removes markdown/code fences and cleans escaped newlines
- Tamil quality rules: natural/simple Tamil; morning “காலை”, evening “மாலை”; closing in English

---

## 9) Google Calendar Integration
- OAuth 2.0: obtain tokens via /auth-url → callback
- Sync endpoint stores Google event id and calendar id
- Event body mapping: title→summary, start_time→start.dateTime, end_time→end.dateTime, etc.

---

## 10) Multi‑Language Support
- English: full English
- Tamil: Subject and name in English; body in natural Tamil; closing in English
- Spanish/French/German/Italian: fully localized content

---

## 11) Troubleshooting
- Time changes after creation: fixed by timezone‑aware conversion (preserve local time → ISO)
- Emails show `\n` or JSON braces: backend converts to HTML; AI cleanup removes artifacts
- Google sync errors: verify OAuth credentials, check logs in backend router

---

## 12) Development
Project structure (top‑level):
- frontend/ — React app
- backend/ — FastAPI API and services
- ai_agent/ — LLM service and prompts
- nginx/ — optional production proxy
- docker-compose.yml — service orchestration

Common commands:
- `docker-compose up -d`
- `docker-compose restart frontend|backend|ai_agent`
- Logs: `docker-compose logs -f <service>`

---

## 13) Security Considerations
- JWT auth, hashed passwords, CORS, input validation
- Store secrets in .env, never commit secrets
- Use TLS/HTTPS in production (Nginx + Let’s Encrypt)

---

## 14) Deployment
- Production compose with Nginx reverse proxy
- Configure domains, HTTPS, environment variables

---

## 15) Changelog (excerpt)
- Improved Tamil generation quality and formatting
- Fixed time preservation on create/edit
- Clean HTML email output without braces or raw `\n`

—
Last Updated: November 5, 2025
