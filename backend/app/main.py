# backend/app/main.py
# Main FastAPI application bootstrapping file, registering routers,
# lifespan hooks, and WebSocket endpoints.

import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.core.config import settings
from app.core.database import engine, Base, get_db
from app.api.websocket import websocket_manager
from app.api.routes import messages, conversations, agents, alerts, dashboard

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("sentiment_system.main")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI Lifespan handler. Manages database tables creation and 
    Redis update subscription tasks on server startup and shutdown.
    """
    logger.info("Initializing Real-Time Sentiment System services...")
    
    # 1. Initialize Database Tables
    try:
        logger.info("Auto-provisioning PostgreSQL database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("PostgreSQL database tables provisioned successfully!")
    except Exception as e:
        logger.critical(f"Failed to auto-provision database tables: {e}")

    # 2. Launch background task to bridge Redis messages to WebSockets
    logger.info("Starting Redis-WebSocket background listener loop...")
    redis_listener_task = asyncio.create_task(
        websocket_manager.listen_for_redis_updates()
    )
    
    yield  # Hand over control to the web server process

    # 3. Shutdown: Clean up and cancel background listener tasks
    logger.info("Shutting down background listener loops...")
    redis_listener_task.cancel()
    try:
        await redis_listener_task
    except asyncio.CancelledError:
        logger.info("Redis-WebSocket listener task successfully cancelled.")
    logger.info("Application shutdown complete.")

# Instantiate FastAPI application
app = FastAPI(
    title="Real-Time AI-Based Support Sentiment Monitoring API",
    description="Full-stack Master's Thesis API for Miva Open University.",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS (Cross-Origin Resource Sharing)
# Allows our React frontend (running on another port like 5173) to fetch data from backend (port 8000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for dev/academic demonstration
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register REST API Routers
app.include_router(messages.router, prefix="/api")
app.include_router(conversations.router, prefix="/api")
app.include_router(agents.router, prefix="/api")
app.include_router(alerts.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")

@app.websocket("/ws/dashboard")
async def websocket_dashboard_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for supervisors to receive real-time sentiment feeds
    and distress alerts without polling the server.
    """
    await websocket_manager.connect(websocket)
    try:
        # Keep the socket connection open and wait for incoming keepalive/text requests
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        # Handle graceful client disconnects
        websocket_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket connection error: {e}")
        websocket_manager.disconnect(websocket)

@app.get("/")
async def welcome_root():
    """
    API Root Welcome endpoint.
    """
    return {
        "project": "Real-Time AI Customer Support Sentiment Monitoring System",
        "institution": "Miva Open University, Nigeria",
        "documentation": "/docs"
    }

@app.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """
    System Health Status check.
    """
    try:
        # Perform simple DB select to confirm connection health
        db.execute(text("SELECT 1"))
        return {
            "status": "healthy",
            "database": "connected",
            "details": {
                "postgres_status": "online",
                "alert_threshold": settings.ALERT_THRESHOLD
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Database connection failed: {str(e)}"
        )
