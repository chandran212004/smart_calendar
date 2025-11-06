from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class EventData(BaseModel):
    title: str
    description: Optional[str] = None
    start_time: str
    end_time: str
    location: Optional[str] = None
    event_type: str = "meeting"
    attendees: List[str] = []

class EmailGenerationRequest(BaseModel):
    event: EventData
    email_type: str  # invitation, reminder, follow_up
    language: str = "en"
    custom_message: Optional[str] = None
    user_name: str

class EmailGenerationResponse(BaseModel):
    subject: str
    content: str

class EventAnalysisResponse(BaseModel):
    suggestions: List[str]
    optimal_time: Optional[str] = None
    estimated_duration: Optional[str] = None
    preparation_items: List[str] = []
