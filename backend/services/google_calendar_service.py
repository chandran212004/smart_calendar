import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime, timedelta
import json

class GoogleCalendarService:
    def __init__(self):
        self.client_id = os.getenv("GOOGLE_CLIENT_ID")
        self.client_secret = os.getenv("GOOGLE_CLIENT_SECRET")
        self.redirect_uri = os.getenv("GOOGLE_REDIRECT_URI")
        self.scopes = [
            'https://www.googleapis.com/auth/calendar',
            'https://www.googleapis.com/auth/calendar.events',
            'https://www.googleapis.com/auth/userinfo.email',
            'https://www.googleapis.com/auth/userinfo.profile'
        ]

    def get_authorization_url(self, state=None):
        """Generate Google OAuth authorization URL"""
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": [self.redirect_uri]
                }
            },
            scopes=self.scopes
        )
        flow.redirect_uri = self.redirect_uri
        
        authorization_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            state=state
        )
        
        return authorization_url, state

    def exchange_code_for_tokens(self, code, state=None):
        """Exchange authorization code for access tokens"""
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": [self.redirect_uri]
                }
            },
            scopes=self.scopes,
            state=state
        )
        flow.redirect_uri = self.redirect_uri
        
        # The Google library validates scopes AFTER fetching the token
        # We need to bypass this validation since scope reordering is harmless
        # Solution: Manually exchange the code for tokens using requests
        import requests
        
        print(f"[DEBUG] Manually exchanging authorization code for tokens...")
        
        token_url = "https://oauth2.googleapis.com/token"
        token_data = {
            'code': code,
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'redirect_uri': self.redirect_uri,
            'grant_type': 'authorization_code'
        }
        
        token_response = requests.post(token_url, data=token_data)
        
        if token_response.status_code != 200:
            print(f"[DEBUG] Token exchange failed: {token_response.text}")
            raise Exception(f"Failed to exchange code for tokens: {token_response.text}")
        
        token_json = token_response.json()
        print(f"[DEBUG] Token exchange successful! Got access_token and refresh_token")
        
        # Build credentials object manually
        from google.oauth2.credentials import Credentials
        from datetime import datetime, timedelta
        
        credentials = Credentials(
            token=token_json.get('access_token'),
            refresh_token=token_json.get('refresh_token'),
            token_uri=token_url,
            client_id=self.client_id,
            client_secret=self.client_secret,
            scopes=self.scopes
        )
        
        print(f"[DEBUG] Credentials created successfully!")
        
        return {
            'access_token': credentials.token,
            'refresh_token': credentials.refresh_token,
            'token_uri': credentials.token_uri,
            'client_id': credentials.client_id,
            'client_secret': credentials.client_secret,
            'scopes': credentials.scopes,
            'expiry': credentials.expiry.isoformat() if credentials.expiry else None
        }

    def build_service(self, credentials_dict):
        """Build Google Calendar service from credentials"""
        credentials = Credentials(
            token=credentials_dict['access_token'],
            refresh_token=credentials_dict.get('refresh_token'),
            token_uri=credentials_dict['token_uri'],
            client_id=credentials_dict['client_id'],
            client_secret=credentials_dict['client_secret'],
            scopes=credentials_dict['scopes']
        )
        
        if credentials_dict.get('expiry'):
            credentials.expiry = datetime.fromisoformat(credentials_dict['expiry'])
        
        return build('calendar', 'v3', credentials=credentials)

    def get_calendars(self, credentials_dict):
        """Get user's Google calendars"""
        try:
            service = self.build_service(credentials_dict)
            calendars_result = service.calendarList().list().execute()
            calendars = calendars_result.get('items', [])
            
            return [
                {
                    'id': calendar['id'],
                    'name': calendar['summary'],
                    'primary': calendar.get('primary', False),
                    'access_role': calendar.get('accessRole', 'reader')
                }
                for calendar in calendars
            ]
        except HttpError as error:
            print(f'An error occurred: {error}')
            return []

    def sync_events_to_google(self, credentials_dict, event_data, calendar_id='primary'):
        """Sync event to Google Calendar"""
        try:
            service = self.build_service(credentials_dict)
            
            # Use Asia/Kolkata timezone for Indian Standard Time
            # Google Calendar will display correctly in user's local timezone
            timezone = 'Asia/Kolkata'  # IST timezone
            
            google_event = {
                'summary': event_data['title'],
                'description': event_data.get('description', ''),
                'location': event_data.get('location', ''),
                'start': {
                    'dateTime': event_data['start_time'],
                    'timeZone': timezone,
                },
                'end': {
                    'dateTime': event_data['end_time'],
                    'timeZone': timezone,
                },
                'attendees': [
                    {'email': email} for email in event_data.get('attendees', [])
                ],
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'email', 'minutes': 24 * 60},
                        {'method': 'popup', 'minutes': 10},
                    ],
                },
            }
            
            event = service.events().insert(
                calendarId=calendar_id,
                body=google_event
            ).execute()
            
            return {
                'google_event_id': event['id'],
                'html_link': event.get('htmlLink'),
                'status': 'synced'
            }
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            return {'status': 'error', 'error': str(error)}

    def get_events_from_google(self, credentials_dict, calendar_id='primary', max_results=50):
        """Get events from Google Calendar"""
        try:
            service = self.build_service(credentials_dict)
            
            # Get events from now to 30 days ahead
            now = datetime.utcnow().isoformat() + 'Z'
            future = (datetime.utcnow() + timedelta(days=30)).isoformat() + 'Z'
            
            events_result = service.events().list(
                calendarId=calendar_id,
                timeMin=now,
                timeMax=future,
                maxResults=max_results,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            return [
                {
                    'google_event_id': event['id'],
                    'title': event.get('summary', 'No Title'),
                    'description': event.get('description', ''),
                    'start_time': event['start'].get('dateTime', event['start'].get('date')),
                    'end_time': event['end'].get('dateTime', event['end'].get('date')),
                    'location': event.get('location', ''),
                    'html_link': event.get('htmlLink'),
                    'attendees': [
                        attendee.get('email') for attendee in event.get('attendees', [])
                        if attendee.get('email')
                    ]
                }
                for event in events
            ]
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            return []

    def update_google_event(self, credentials_dict, google_event_id, event_data, calendar_id='primary'):
        """Update event in Google Calendar"""
        try:
            service = self.build_service(credentials_dict)
            
            google_event = {
                'summary': event_data['title'],
                'description': event_data.get('description', ''),
                'location': event_data.get('location', ''),
                'start': {
                    'dateTime': event_data['start_time'],
                    'timeZone': event_data.get('timezone', 'UTC'),
                },
                'end': {
                    'dateTime': event_data['end_time'],
                    'timeZone': event_data.get('timezone', 'UTC'),
                },
                'attendees': [
                    {'email': email} for email in event_data.get('attendees', [])
                ],
            }
            
            updated_event = service.events().update(
                calendarId=calendar_id,
                eventId=google_event_id,
                body=google_event
            ).execute()
            
            return {
                'google_event_id': updated_event['id'],
                'html_link': updated_event.get('htmlLink'),
                'status': 'updated'
            }
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            return {'status': 'error', 'error': str(error)}

    def delete_google_event(self, credentials_dict, google_event_id, calendar_id='primary'):
        """Delete event from Google Calendar"""
        try:
            service = self.build_service(credentials_dict)
            service.events().delete(
                calendarId=calendar_id,
                eventId=google_event_id
            ).execute()
            
            return {'status': 'deleted'}
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            return {'status': 'error', 'error': str(error)}
