import os
import json
import re
from typing import Dict, Any
from datetime import datetime
from groq import Groq


class AIEmailGenerator:
    def __init__(self):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model = "llama-3.1-8b-instant"
    
    async def generate_email(
        self,
        event_data: Dict[str, Any],
        email_type: str,
        language: str = "en",
        custom_message: str = None,
        user_name: str = "Organizer"
    ) -> Dict[str, str]:
        """Generate personalized email content using Groq LLM with robust JSON extraction"""
        
        # Format event datetime
        start_time = datetime.fromisoformat(event_data["start_time"].replace('Z', '+00:00'))
        end_time = datetime.fromisoformat(event_data["end_time"].replace('Z', '+00:00'))
        
        # Format times based on language
        if language == "ta":
            # Tamil time format
            start_hour = start_time.strftime("%I:%M").lstrip('0')
            end_hour = end_time.strftime("%I:%M").lstrip('0')
            start_period = "காலை" if start_time.hour < 12 else "மாலை"
            end_period = "காலை" if end_time.hour < 12 else "மாலை"
            time_str = f"{start_period} {start_hour} - {end_period} {end_hour}"
        else:
            # English/other languages time format
            time_str = f"{start_time.strftime('%I:%M %p')} - {end_time.strftime('%I:%M %p')}"
        
        date_str = start_time.strftime("%A, %B %d, %Y")
        
        # Extract recipient name
        attendees = event_data.get('attendees', [])
        recipient_name = self._extract_recipient_name(attendees)
        
        # Create prompt
        prompt = self._create_prompt(
            event_data=event_data,
            email_type=email_type,
            language=language,
            custom_message=custom_message,
            recipient_name=recipient_name,
            date_str=date_str,
            time_str=time_str
        )
        
        try:
            # Call Groq API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": """You are a professional email writer. Generate emails in JSON format ONLY.
                        
CRITICAL RULES:
1. Return ONLY a valid JSON object: {"subject": "...", "content": "..."}
2. NO markdown, NO code blocks, NO extra text
3. The "content" field must contain ONLY plain text email body
4. Use \\n for line breaks in content
5. NEVER include JSON syntax inside the content field
6. Content should be natural, professional email text"""
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=1500
            )
            
            # Extract and clean response
            raw_content = response.choices[0].message.content.strip()
            result = self._extract_json(raw_content)
            
            # Final cleanup
            if 'content' in result:
                result['content'] = self._clean_content(result['content'])
            
            return result
            
        except Exception as e:
            print(f"Error generating email: {str(e)}")
            return {
                "subject": f"{email_type.title()}: {event_data['title']}",
                "content": f"Error generating email content: {str(e)}"
            }
    
    def _extract_recipient_name(self, attendees: list) -> str:
        """Extract clean recipient name from email"""
        if not attendees or len(attendees) == 0:
            return "Recipient"
        
        email = attendees[0]
        if '@' not in email:
            return email
        
        name_part = email.split('@')[0]
        name_part = re.sub(r'[._\d]+', ' ', name_part)
        words = [w.capitalize() for w in name_part.split() if w]
        return ' '.join(words) if words else "Recipient"
    
    def _analyze_event_context(self, title: str, description: str, location: str) -> str:
        """Analyze event to determine context type"""
        text = f"{title} {description} {location}".lower()
        
        # Wedding/Marriage (check first - high priority)
        if any(word in text for word in ['marriage', 'wedding', 'திருமணம்', 'marry', 'bride', 'groom', 'reception', 'ceremony']):
            return "Wedding/Marriage - Focus on celebration, dress formally, gift, congratulations, joyful occasion"
        
        # Birthday/Anniversary
        if any(word in text for word in ['birthday', 'பிறந்தநாள்', 'anniversary', 'celebration', 'party']):
            return "Birthday/Celebration - Focus on joy, gifts, wishes, celebration"
        
        # Religious/Spiritual (but NOT marriage)
        if any(word in text for word in ['temple', 'கோயில்', 'church', 'mosque', 'prayer', 'worship', 'spiritual', 'adiyogi', 'statue', 'deity']):
            return "Religious/Spiritual visit - Focus on peaceful atmosphere, dress code, spiritual significance"
        
        # Education
        if any(word in text for word in ['school', 'பள்ளி', 'class', 'education', 'learning', 'student', 'teacher', 'study']):
            return "Educational event - Focus on learning objectives, student participation"
        
        # Shopping/Purchase
        if any(word in text for word in ['shop', 'buy', 'purchase', 'வாங்க', 'mall', 'store', 'shopping']):
            return "Shopping/Purchase - Focus on items to buy, budget, shopping list"
        
        # Social/Outing
        if any(word in text for word in ['outing', 'trip', 'visit', 'picnic', 'fun']):
            return "Social outing - Focus on casual atmosphere, enjoyment, no formal requirements"
        
        # Business/Work
        if any(word in text for word in ['meeting', 'business', 'work', 'project', 'discussion', 'agenda', 'conference']):
            return "Business meeting - Focus on agenda, preparation, professional discussion"
        
        # Default
        return "General event - Focus on purpose and relevant details"
    
    def _extract_json(self, raw_content: str) -> Dict[str, str]:
        """Robustly extract JSON from AI response"""
        # Remove markdown code blocks
        content = re.sub(r'```json\s*', '', raw_content)
        content = re.sub(r'```\s*', '', content)
        
        # Find JSON object
        match = re.search(r'\{[^{}]*"subject"[^{}]*"content"[^{}]*\}', content, re.DOTALL)
        if match:
            json_str = match.group(0)
            try:
                return json.loads(json_str)
            except json.JSONDecodeError:
                pass
        
        # Fallback: try to parse entire content
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            # Last resort: extract manually
            subject_match = re.search(r'"subject"\s*:\s*"([^"]*)"', content)
            content_match = re.search(r'"content"\s*:\s*"(.*)"', content, re.DOTALL)
            
            return {
                "subject": subject_match.group(1) if subject_match else "Meeting Invitation",
                "content": content_match.group(1) if content_match else content
            }
    
    def _clean_content(self, content: str) -> str:
        """Clean email content - remove all formatting artifacts"""
        # Replace escaped newlines with actual newlines
        content = content.replace('\\n', '\n')
        
        # Remove markdown formatting
        content = re.sub(r'\*\*([^*]+)\*\*', r'\1', content)  # **bold** -> bold
        content = re.sub(r'__([^_]+)__', r'\1', content)      # __bold__ -> bold
        content = re.sub(r'\*([^*]+)\*', r'\1', content)      # *italic* -> italic
        content = re.sub(r'_([^_]+)_', r'\1', content)        # _italic_ -> italic
        content = re.sub(r'`([^`]+)`', r'\1', content)        # `code` -> code
        
        # Remove any JSON artifacts
        content = re.sub(r'^\s*[{}\[\]"\']', '', content)
        content = re.sub(r'[{}\[\]"\']\s*$', '', content)
        
        # Remove multiple consecutive newlines
        content = re.sub(r'\n{3,}', '\n\n', content)
        
        return content.strip()
    
    def _create_prompt(
        self,
        event_data: Dict[str, Any],
        email_type: str,
        language: str,
        custom_message: str,
        recipient_name: str,
        date_str: str,
        time_str: str
    ) -> str:
        """Create language-specific prompt"""
        
        title = event_data['title']
        description = event_data.get('description', 'No description')
        location = event_data.get('location', 'TBD')
        
        if language == "en":
            return self._english_prompt(email_type, title, description, date_str, time_str, location, recipient_name, custom_message)
        elif language == "ta":
            return self._tamil_prompt(email_type, title, description, date_str, time_str, location, recipient_name, custom_message)
        elif language == "es":
            return self._spanish_prompt(email_type, title, description, date_str, time_str, location, recipient_name, custom_message)
        elif language == "fr":
            return self._french_prompt(email_type, title, description, date_str, time_str, location, recipient_name, custom_message)
        elif language == "de":
            return self._german_prompt(email_type, title, description, date_str, time_str, location, recipient_name, custom_message)
        elif language == "it":
            return self._italian_prompt(email_type, title, description, date_str, time_str, location, recipient_name, custom_message)
        else:
            return self._english_prompt(email_type, title, description, date_str, time_str, location, recipient_name, custom_message)
    
    def _english_prompt(self, email_type, title, description, date_str, time_str, location, recipient_name, custom_message):
        """English email prompt - context-aware"""
        
        # Analyze event context
        context_hints = self._analyze_event_context(title, description, location)
        
        base = f"""Generate a natural, context-aware {email_type} email in English.

Event Context:
- Title: {title}
- Description: {description}
- Date: {date_str}
- Time: {time_str}
- Location: {location}
- Recipient: {recipient_name}
{f'- Custom message: {custom_message}' if custom_message else ''}

CRITICAL INSTRUCTIONS:
1. Write like a REAL PERSON, not a template
2. Understand the event type: {context_hints}
3. Make content RELEVANT to the actual purpose
4. NO generic phrases like "bring documents" unless it makes sense
5. NO markdown formatting (**, __, etc.) - plain text only
6. Be warm and natural, not robotic

Structure:
1. Subject: "{email_type.title()}: {title}"
2. Greeting: "Dear {recipient_name},"
3. Natural opening (1-2 sentences) - explain WHY this meeting/event
4. Meeting Details (plain text, no special characters):
   Title: {title}
   Date: {date_str}
   Time: {time_str}
   Location: {location}
   Purpose: {description}
5. Context-appropriate instructions (only if relevant to event type)
6. Warm closing
7. Signature: "Naveen"

EXAMPLES OF CONTEXT-AWARE CONTENT:
- Wedding/Marriage: Mention celebration, dress formally, congratulations, joyful occasion, blessings
- Birthday/Celebration: Mention joy, gifts, wishes, celebration
- Temple/Religious visit: Mention dress code, peaceful atmosphere, spiritual significance
- School/Education: Mention learning objectives, student participation
- Shopping/Outing: Mention items to purchase, meeting point
- Business meeting: Mention agenda, preparation needed
- Social gathering: Mention casual atmosphere, no formal requirements

Return ONLY JSON: {{"subject": "...", "content": "..."}}
Use \\n for line breaks. NO markdown. Be natural and relevant."""
        return base
    
    def _tamil_prompt(self, email_type, title, description, date_str, time_str, location, recipient_name, custom_message):
        """Tamil email prompt - ULTRA STRICT for natural Tamil"""
        tamil_date = self._convert_date_to_tamil(date_str)
        context_hints = self._analyze_event_context(title, description, location)
        
        # Create context-specific Tamil opening
        if "Wedding" in context_hints or "Marriage" in context_hints:
            tamil_opening_hint = "நாங்கள் உங்களை திருமணத்திற்கு அழைக்கிறோம். இது ஒரு மகிழ்ச்சியான நிகழ்வு."
        elif "Religious" in context_hints or "Spiritual" in context_hints:
            tamil_opening_hint = "நாங்கள் உங்களை கோயில் பார்வைக்கு அழைக்கிறோம். இது ஒரு அமைதியான ஆன்மீக பயணம்."
        elif "Business" in context_hints:
            tamil_opening_hint = "நாங்கள் உங்களை இந்த முக்கிய கூட்டத்திற்கு அழைக்கிறோம். நாம் திட்டம் பற்றி பேச வேண்டும்."
        elif "Birthday" in context_hints:
            tamil_opening_hint = "நாங்கள் உங்களை பிறந்தநாள் கொண்டாட்டத்திற்கு அழைக்கிறோம். இது ஒரு மகிழ்ச்சியான நாள்."
        elif "Shopping" in context_hints:
            tamil_opening_hint = "நாங்கள் ஒன்றாக ஷாப்பிங் செல்ல விரும்புகிறோம். நமக்கு தேவையான பொருட்களை வாங்கலாம்."
        else:
            tamil_opening_hint = "நாங்கள் உங்களை இந்த நிகழ்வுக்கு அழைக்கிறோம்."
        
        return f"""YOU MUST write SIMPLE, NATURAL Tamil like a real Tamil person speaks.

Event: {title} - {description}
Context: {context_hints}
Date: {tamil_date}
Time: {time_str}
Location: {location}

ABSOLUTE REQUIREMENTS:
1. Subject in ENGLISH: "{email_type.title()}: {title}"
2. Greeting in ENGLISH: "Dear {recipient_name},"
3. First sentence MUST be similar to: "{tamil_opening_hint}"
4. Use ONLY these simple Tamil words: நாங்கள், உங்களை, அழைக்கிறோம், வரவும், தயவுசெய்து
5. NO poetic/literary Tamil - ONLY spoken Tamil
6. Time is PRE-FORMATTED: {time_str} - USE EXACTLY AS-IS
7. NO markdown - plain text only
8. Signature: "Naveen"

Meeting Details Format (copy exactly):
தலைப்பு: {title}
தேதி: {tamil_date}
நேரம்: {time_str}
இடம்: {location}
நோக்கம்: {description}

STRICT CONTEXT RULES:
- Business meeting → "நாம் திட்டம் பற்றி பேச வேண்டும்" (we need to discuss project)
- Wedding → "மகிழ்ச்சியான நிகழ்வு" (joyful event) + "வாழ்த்துங்கள்" (congratulations)
- Temple → "ஆன்மீக பயணம்" (spiritual journey) + "அமைதியான" (peaceful)
- Birthday → "பிறந்தநாள் கொண்டாட்டம்" (birthday celebration)
- Shopping → "ஷாப்பிங் செல்ல" (go shopping) + "பொருட்கள் வாங்க" (buy items)

FORBIDDEN PHRASES (NEVER USE):
❌ "சத்தியம் செல்லம் சந்திப்பது" (nonsense)
❌ "நன்றி செலுத்தும் பெருமையுடையவரே" (too poetic)
❌ "வாழ்க்கை அலங்காரியாக" (doesn't make sense)
❌ Any phrase that sounds like Google Translate

GOOD TAMIL EXAMPLES:
✅ Business: "நாங்கள் உங்களை இந்த முக்கிய கூட்டத்திற்கு அழைக்கிறோம். நாம் திட்டம் பற்றி பேச வேண்டும்."
✅ Wedding: "நாங்கள் உங்களை திருமணத்திற்கு அழைக்கிறோம். இது ஒரு மகிழ்ச்சியான நிகழ்வு."
✅ Temple: "நாங்கள் உங்களை கோயில் பார்வைக்கு அழைக்கிறோம். இது ஒரு அமைதியான ஆன்மீக பயணம்."

Return ONLY JSON: {{"subject": "...", "content": "..."}}
Write EXACTLY like the good examples above. Keep it SIMPLE and NATURAL."""
    
    def _spanish_prompt(self, email_type, title, description, date_str, time_str, location, recipient_name, custom_message):
        """Spanish email prompt"""
        return f"""Generate a professional {email_type} email in Spanish.

Event: {title}
Description: {description}
Date: {date_str}
Time: {time_str}
Location: {location}
Recipient: {recipient_name}

Structure:
1. Subject: "{email_type.title()}: {title}"
2. Greeting: "Estimado/a {recipient_name},"
3. Professional invitation in Spanish
4. Meeting details in Spanish
5. Closing: "Naveen"

Return ONLY JSON: {{"subject": "...", "content": "..."}}"""
    
    def _french_prompt(self, email_type, title, description, date_str, time_str, location, recipient_name, custom_message):
        """French email prompt"""
        return f"""Generate a professional {email_type} email in French.

Event: {title}
Description: {description}
Date: {date_str}
Time: {time_str}
Location: {location}
Recipient: {recipient_name}

Structure:
1. Subject: "{email_type.title()}: {title}"
2. Greeting: "Bonjour {recipient_name},"
3. Professional invitation in French
4. Meeting details in French
5. Closing: "Naveen"

Return ONLY JSON: {{"subject": "...", "content": "..."}}"""
    
    def _german_prompt(self, email_type, title, description, date_str, time_str, location, recipient_name, custom_message):
        """German email prompt"""
        return f"""Generate a professional {email_type} email in German.

Event: {title}
Description: {description}
Date: {date_str}
Time: {time_str}
Location: {location}
Recipient: {recipient_name}

Structure:
1. Subject: "{email_type.title()}: {title}"
2. Greeting: "Sehr geehrte/r {recipient_name},"
3. Professional invitation in German
4. Meeting details in German
5. Closing: "Naveen"

Return ONLY JSON: {{"subject": "...", "content": "..."}}"""
    
    def _italian_prompt(self, email_type, title, description, date_str, time_str, location, recipient_name, custom_message):
        """Italian email prompt"""
        return f"""Generate a professional {email_type} email in Italian.

Event: {title}
Description: {description}
Date: {date_str}
Time: {time_str}
Location: {location}
Recipient: {recipient_name}

Structure:
1. Subject: "{email_type.title()}: {title}"
2. Greeting: "Gentile {recipient_name},"
3. Professional invitation in Italian
4. Meeting details in Italian
5. Closing: "Naveen"

Return ONLY JSON: {{"subject": "...", "content": "..."}}"""
    
    def _convert_date_to_tamil(self, english_date: str) -> str:
        """Convert English date to Tamil"""
        # Simple conversion - you can enhance this
        months = {
            "January": "ஜனவரி", "February": "பிப்ரவரி", "March": "மார்ச்",
            "April": "ஏப்ரல்", "May": "மே", "June": "ஜூன்",
            "July": "ஜூலை", "August": "ஆகஸ்ட்", "September": "செப்டம்பர்",
            "October": "அக்டோபர்", "November": "நவம்பர்", "December": "டிசம்பர்"
        }
        
        days = {
            "Monday": "திங்கள்", "Tuesday": "செவ்வாய்", "Wednesday": "புதன்",
            "Thursday": "வியாழன்", "Friday": "வெள்ளி",
            "Saturday": "சனி", "Sunday": "ஞாயிறு"
        }
        
        tamil_date = english_date
        for eng, tam in months.items():
            tamil_date = tamil_date.replace(eng, tam)
        for eng, tam in days.items():
            tamil_date = tamil_date.replace(eng, tam)
        
        return tamil_date
    
    async def analyze_event(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze event and provide suggestions"""
        return {
            "suggestions": ["Event analysis feature coming soon"],
            "preparation_items": [],
            "optimal_duration": "60 minutes",
            "meeting_tips": []
        }
