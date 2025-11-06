from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from schemas import EmailGenerationRequest, EmailGenerationResponse
from services.ai_service import AIEmailGenerator

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Starting Smart Calendar AI Agent...")
    yield
    # Shutdown
    print("Shutting down Smart Calendar AI Agent...")

app = FastAPI(
    title="Smart Calendar AI Agent",
    description="AI-powered email generation for calendar events",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize AI service
ai_generator = AIEmailGenerator()

@app.get("/")
async def root():
    return {"message": "Smart Calendar AI Agent is running!"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "ai_agent"}

@app.post("/generate-email", response_model=EmailGenerationResponse)
async def generate_email(request: EmailGenerationRequest):
    try:
        result = await ai_generator.generate_email(
            event_data=request.event.dict(),
            email_type=request.email_type,
            language=request.language,
            custom_message=request.custom_message,
            user_name=request.user_name
        )
        
        return EmailGenerationResponse(
            subject=result["subject"],
            content=result["content"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate email: {str(e)}")

@app.post("/analyze-event")
async def analyze_event(event_data: dict):
    """Analyze event and provide suggestions"""
    try:
        analysis = await ai_generator.analyze_event(event_data)
        return analysis
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to analyze event: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
