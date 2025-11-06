from pydantic import BaseModel, EmailStr, validator
from datetime import datetime
from typing import List, Optional, Dict, Any
import pytz

class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class EventBase(BaseModel):
    title: str
    description: Optional[str] = None
    start_time: datetime
    end_time: datetime
    location: Optional[str] = None
    event_type: str = "meeting"
    attendees: Optional[List[str]] = []
    is_all_day: bool = False
    timezone: str = "UTC"

class EventCreate(EventBase):
    pass

class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    location: Optional[str] = None
    event_type: Optional[str] = None
    attendees: Optional[List[str]] = None
    is_all_day: Optional[bool] = None
    timezone: Optional[str] = None

class EventResponse(EventBase):
    id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class EmailLogBase(BaseModel):
    subject: str
    content: str
    recipients: List[str]
    email_type: str
    language: str = "en"

class EmailLogCreate(EmailLogBase):
    event_id: int

class EmailLogResponse(EmailLogBase):
    id: int
    event_id: Optional[int] = None
    user_id: int
    status: str
    sent_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class EmailGenerationRequest(BaseModel):
    event_id: int
    email_type: str  # invitation, reminder, follow_up
    language: str = "en"
    custom_message: Optional[str] = None

class EmailGenerationResponse(BaseModel):
    subject: str
    content: str
    recipients: List[str]

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
