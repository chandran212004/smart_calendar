from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
import httpx
import os
from database import get_db
from models import EmailLog, Event, User
from schemas import EmailGenerationRequest, EmailGenerationResponse, EmailLogResponse
from pydantic import BaseModel
from auth import get_current_user
from services.email_service import send_email

router = APIRouter()

@router.post("/generate", response_model=EmailGenerationResponse)
async def generate_email(
    request: EmailGenerationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Get the event
    event = db.query(Event).filter(
        Event.id == request.event_id,
        Event.owner_id == current_user.id
    ).first()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Call AI agent to generate email
    ai_agent_url = os.getenv("AI_AGENT_URL", "http://ai_agent:8001")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{ai_agent_url}/generate-email",
                json={
                    "event": {
                        "title": event.title,
                        "description": event.description,
                        "start_time": event.start_time.isoformat(),
                        "end_time": event.end_time.isoformat(),
                        "location": event.location,
                        "event_type": event.event_type,
                        "attendees": event.attendees or []
                    },
                    "email_type": request.email_type,
                    "language": request.language,
                    "custom_message": request.custom_message,
                    "user_name": current_user.full_name or current_user.username
                }
            )
            response.raise_for_status()
            ai_response = response.json()
            
            return EmailGenerationResponse(
                subject=ai_response["subject"],
                content=ai_response["content"],
                recipients=event.attendees or []
            )
            
        except httpx.RequestError as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to connect to AI agent: {str(e)}"
            )
        except httpx.HTTPStatusError as e:
            raise HTTPException(
                status_code=e.response.status_code,
                detail=f"AI agent error: {e.response.text}"
            )

@router.post("/send")
async def send_generated_email(
    request: EmailGenerationRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Generate email first
    email_response = await generate_email(request, db, current_user)
    
    # Get the event for recipients
    event = db.query(Event).filter(
        Event.id == request.event_id,
        Event.owner_id == current_user.id
    ).first()
    
    if not event or not event.attendees:
        raise HTTPException(status_code=400, detail="No recipients found for this event")
    
    # Create email log
    email_log = EmailLog(
        subject=email_response.subject,
        content=email_response.content,
        recipients=event.attendees,
        email_type=request.email_type,
        language=request.language,
        event_id=request.event_id,
        user_id=current_user.id,
        status="pending"
    )
    db.add(email_log)
    db.commit()
    db.refresh(email_log)
    
    # Send email in background
    background_tasks.add_task(
        send_email,
        email_log.id,
        email_response.subject,
        email_response.content,
        event.attendees,
        current_user.email
    )
    
    return {"message": "Email is being sent", "email_log_id": email_log.id}

@router.get("/logs", response_model=List[EmailLogResponse])
def get_email_logs(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logs = db.query(EmailLog).filter(
        EmailLog.user_id == current_user.id
    ).offset(skip).limit(limit).all()
    return logs

@router.get("/logs/{log_id}", response_model=EmailLogResponse)
def get_email_log(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    log = db.query(EmailLog).filter(
        EmailLog.id == log_id,
        EmailLog.user_id == current_user.id
    ).first()
    
    if not log:
        raise HTTPException(status_code=404, detail="Email log not found")
    
    return log

class CustomEmailRequest(BaseModel):
    recipient_email: str
    subject: str
    content: str
    email_type: str = "custom"

@router.post("/send-custom")
async def send_custom_email(
    request: CustomEmailRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Send a custom email with provided content"""
    try:
        # Create email log
        email_log = EmailLog(
            subject=request.subject,
            content=request.content,
            recipients=[request.recipient_email],
            email_type=request.email_type,
            language="en",
            user_id=current_user.id,
            status="pending"
        )
        db.add(email_log)
        db.commit()
        
        # Send email in background
        background_tasks.add_task(
            send_email,
            to_email=request.recipient_email,
            subject=request.subject,
            content=request.content,
            email_log_id=email_log.id,
            db=db
        )
        
        return {"message": "Email sent successfully", "email_log_id": email_log.id}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")
