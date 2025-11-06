from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel
import json

from database import get_db
from models import User, Event, GoogleCalendarToken
from auth import get_current_user
from services.google_calendar_service import GoogleCalendarService
from schemas import EventCreate, EventResponse

router = APIRouter()
google_service = GoogleCalendarService()

@router.get("/auth/url")
async def get_google_auth_url(
    current_user: User = Depends(get_current_user)
):
    """Get Google OAuth authorization URL"""
    try:
        auth_url, state = google_service.get_authorization_url(state=str(current_user.id))
        return {
            "authorization_url": auth_url,
            "state": state
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate authorization URL: {str(e)}"
        )

class GoogleCallbackRequest(BaseModel):
    code: str
    state: str

@router.post("/auth/callback")
async def google_auth_callback(
    request: GoogleCallbackRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Handle Google OAuth callback"""
    try:
        print(f"[DEBUG] Callback received - User ID: {current_user.id}, State: {request.state}")
        
        # Verify state matches user ID
        if request.state != str(current_user.id):
            print(f"[DEBUG] State mismatch! Expected: {current_user.id}, Got: {request.state}")
            raise HTTPException(
                status_code=400,
                detail=f"Invalid state parameter. Expected: {current_user.id}, Got: {request.state}"
            )
        
        print(f"[DEBUG] Exchanging code for tokens...")
        # Exchange code for tokens
        tokens = google_service.exchange_code_for_tokens(request.code, request.state)
        print(f"[DEBUG] Tokens received successfully")
        
        # Store or update tokens in database
        existing_token = db.query(GoogleCalendarToken).filter(
            GoogleCalendarToken.user_id == current_user.id
        ).first()
        
        if existing_token:
            print(f"[DEBUG] Updating existing token for user {current_user.id}")
            existing_token.access_token = tokens['access_token']
            existing_token.refresh_token = tokens.get('refresh_token')
            existing_token.token_data = json.dumps(tokens)
        else:
            print(f"[DEBUG] Creating new token for user {current_user.id}")
            new_token = GoogleCalendarToken(
                user_id=current_user.id,
                access_token=tokens['access_token'],
                refresh_token=tokens.get('refresh_token'),
                token_data=json.dumps(tokens)
            )
            db.add(new_token)
        
        db.commit()
        print(f"[DEBUG] Token saved to database successfully")
        
        return {"message": "Google Calendar connected successfully", "success": True}
        
    except HTTPException as he:
        print(f"[DEBUG] HTTP Exception: {he.detail}")
        raise he
    except Exception as e:
        print(f"[DEBUG] Exception in callback: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process callback: {str(e)}"
        )

@router.get("/calendars")
async def get_google_calendars(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get user's Google calendars"""
    try:
        # Get stored tokens
        token_record = db.query(GoogleCalendarToken).filter(
            GoogleCalendarToken.user_id == current_user.id
        ).first()
        
        if not token_record:
            raise HTTPException(
                status_code=404,
                detail="Google Calendar not connected. Please connect first."
            )
        
        tokens = json.loads(token_record.token_data)
        calendars = google_service.get_calendars(tokens)
        
        return {"calendars": calendars}
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch calendars: {str(e)}"
        )

class SyncEventRequest(BaseModel):
    calendar_id: str = "primary"

@router.post("/sync-event/{event_id}")
async def sync_event_to_google(
    event_id: int,
    request: SyncEventRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Sync specific event to Google Calendar"""
    try:
        print(f"[DEBUG] Syncing event {event_id} to Google Calendar")
        calendar_id = request.calendar_id
        # Get the event
        event = db.query(Event).filter(
            Event.id == event_id,
            Event.owner_id == current_user.id
        ).first()
        
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        
        # Get stored tokens
        token_record = db.query(GoogleCalendarToken).filter(
            GoogleCalendarToken.user_id == current_user.id
        ).first()
        
        if not token_record:
            raise HTTPException(
                status_code=404,
                detail="Google Calendar not connected. Please connect first."
            )
        
        tokens = json.loads(token_record.token_data)
        
        # Prepare event data
        event_data = {
            'title': event.title,
            'description': event.description,
            'start_time': event.start_time.isoformat(),
            'end_time': event.end_time.isoformat(),
            'location': event.location,
            'timezone': event.timezone,
            'attendees': event.attendees or []
        }
        
        # Sync to Google Calendar
        print(f"[DEBUG] Calling sync_events_to_google with calendar_id: {calendar_id}")
        result = google_service.sync_events_to_google(tokens, event_data, calendar_id)
        print(f"[DEBUG] Sync result: {result}")
        
        if result.get('status') == 'synced':
            # Store Google event ID in our database
            event.google_event_id = result['google_event_id']
            event.google_calendar_id = calendar_id
            db.commit()
            print(f"[DEBUG] Event synced successfully, google_event_id: {result['google_event_id']}")
        else:
            print(f"[ERROR] Sync failed: {result}")
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to sync event: {str(e)}"
        )

@router.get("/import-events")
async def import_google_events(
    calendar_id: str = "primary",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Import events from Google Calendar"""
    try:
        # Get stored tokens
        token_record = db.query(GoogleCalendarToken).filter(
            GoogleCalendarToken.user_id == current_user.id
        ).first()
        
        if not token_record:
            raise HTTPException(
                status_code=404,
                detail="Google Calendar not connected. Please connect first."
            )
        
        tokens = json.loads(token_record.token_data)
        
        # Get events from Google Calendar
        google_events = google_service.get_events_from_google(tokens, calendar_id)
        
        imported_count = 0
        for google_event in google_events:
            # Check if event already exists
            existing_event = db.query(Event).filter(
                Event.google_event_id == google_event['google_event_id'],
                Event.owner_id == current_user.id
            ).first()
            
            if not existing_event:
                # Create new event
                new_event = Event(
                    title=google_event['title'],
                    description=google_event['description'],
                    start_time=google_event['start_time'],
                    end_time=google_event['end_time'],
                    location=google_event['location'],
                    owner_id=current_user.id,
                    google_event_id=google_event['google_event_id'],
                    google_calendar_id=calendar_id,
                    attendees=google_event['attendees']
                )
                db.add(new_event)
                imported_count += 1
        
        db.commit()
        
        return {
            "message": f"Successfully imported {imported_count} events from Google Calendar",
            "imported_count": imported_count,
            "total_events": len(google_events)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to import events: {str(e)}"
        )

@router.delete("/disconnect")
async def disconnect_google_calendar(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Disconnect Google Calendar"""
    try:
        token_record = db.query(GoogleCalendarToken).filter(
            GoogleCalendarToken.user_id == current_user.id
        ).first()
        
        if token_record:
            db.delete(token_record)
            db.commit()
        
        return {"message": "Google Calendar disconnected successfully"}
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to disconnect: {str(e)}"
        )

@router.get("/status")
async def get_connection_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Check Google Calendar connection status"""
    print(f"[DEBUG] Checking connection status for user {current_user.id} ({current_user.username})")
    
    token_record = db.query(GoogleCalendarToken).filter(
        GoogleCalendarToken.user_id == current_user.id
    ).first()
    
    is_connected = token_record is not None
    print(f"[DEBUG] Connection status: {'CONNECTED' if is_connected else 'NOT CONNECTED'}")
    
    if token_record:
        print(f"[DEBUG] Token found - Created at: {token_record.created_at}")
    
    return {
        "connected": is_connected,
        "user_email": current_user.email
    }
