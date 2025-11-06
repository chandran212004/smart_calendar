from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from database import engine, get_db
from models import Base
from routers import events, users, emails, google_calendar
from auth import get_current_user

load_dotenv()

# Tables are created by startup script

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Starting Smart Calendar Backend...")
    yield
    # Shutdown
    print("Shutting down Smart Calendar Backend...")

app = FastAPI(
    title="Smart Calendar API",
    description="AI-powered calendar with email generation",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"]
)

# Security
security = HTTPBearer()

# Include routers
app.include_router(users.router, prefix="/api/users", tags=["users"])
app.include_router(events.router, prefix="/api/events", tags=["events"])
app.include_router(emails.router, prefix="/api/emails", tags=["emails"])
app.include_router(google_calendar.router, prefix="/api/google-calendar", tags=["google-calendar"])

@app.get("/")
async def root():
    return {"message": "Smart Calendar API is running!"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "backend"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
