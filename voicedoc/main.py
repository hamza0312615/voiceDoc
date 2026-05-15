"""
Main FastAPI app setup.
"""
import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from database import init_db
from scheduler import get_scheduler
from webhook import router as webhook_router

# Create FastAPI application
app = FastAPI(
    title="VoiceDoc API",
    version="1.0.0",
    description="AI Medical Assistant for Rural Pakistan"
)

# Get scheduler instance
scheduler = get_scheduler()

@app.on_event("startup")
async def startup_event():
    """
    On startup tasks:
    - Create db tables
    - Start scheduler
    - Create /tmp/ and static/ dirs
    """
    print("VoiceDoc is starting up...")

    # Create tables
    init_db()

    # Start APScheduler
    scheduler.start()

    # Create directories
    os.makedirs('/tmp', exist_ok=True)

    static_dir = os.path.join(os.getcwd(), 'static')
    os.makedirs(static_dir, exist_ok=True)

    print("VoiceDoc is running")

@app.on_event("shutdown")
async def shutdown_event():
    """
    On shutdown tasks:
    - Stop APScheduler gracefully
    """
    print("Shutting down VoiceDoc...")
    scheduler.shutdown(wait=False)

# Mount static files folder at /static path
app.mount("/static", StaticFiles(directory="static"), name="static")

# Include webhook router
app.include_router(webhook_router)

@app.get("/health")
async def health_check():
    """
    Health check endpoint.
    """
    return {"status": "healthy", "service": "VoiceDoc"}

@app.get("/")
async def root():
    """
    Root endpoint.
    """
    return {
        "message": "VoiceDoc API is running",
        "docs": "/docs"
    }
