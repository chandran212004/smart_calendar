# Smart Calendar System

An intelligent calendar that combines event management, AI‑powered multi‑language email generation, and Google Calendar synchronization.

## Quick Start

1) Prerequisites
- Docker Desktop installed
- Groq API key (for AI)
- Google OAuth credentials (for Calendar sync)

2) Clone and run
```bash
git clone <repo-url>
cd smart_calendar
cp .env.example .env   # or create .env with your secrets
# fill DB, JWT, SMTP, GOOGLE_*, GROQ_API_KEY

docker-compose up -d
```

3) Open services
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs (Swagger): http://localhost:8000/docs

## Key Features
- Event CRUD (create, edit, delete) with attendees
- AI email generation: Invitation, Reminder, Follow‑up
- Languages: English, Tamil, Spanish, French, German, Italian
- Tamil rules: Subject and name in English, body in simple natural Tamil, closing in English: `Best regards,\nSmart Calendar System`
- Google Calendar sync with OAuth 2.0
- Timezone‑safe event creation/editing (no time shifts)

## Important Commands
```bash
docker-compose restart frontend
docker-compose restart backend
docker-compose restart ai_agent
docker-compose logs -f frontend
```

## Repository Structure
```
smart_calendar/
├── frontend/           # React app (Calendar, EventModal, EmailModal)
├── backend/            # FastAPI app (events, emails, google_calendar)
├── ai_agent/           # AI service (prompts, JSON parsing, Groq)
├── nginx/              # Optional Nginx config for prod
└── docker-compose.yml  # Services orchestration
```

## Troubleshooting
- Time changes after create/edit → fixed via timezone‑aware ISO conversion
- Emails show `\n`/braces → backend formats to HTML and AI cleanup removes JSON artifacts
- Google sync fails → verify OAuth credentials, check backend logs

## Documentation
- Professional Guide: `PROJECT_DOCUMENTATION.md`
- API Docs: Swagger at `/docs` on backend

## License
Your chosen license.
