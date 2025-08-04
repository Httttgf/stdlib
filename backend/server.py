from fastapi import FastAPI, APIRouter, WebSocket, Depends
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from pathlib import Path
import os
import logging

# Import database
from database import connect_to_mongo, close_mongo_connection

# Import routers
from routers.auth import router as auth_router
from routers.users import router as users_router  
from routers.servers import router as servers_router
from routers.messages import router as messages_router
from routers.marketplace import router as marketplace_router

# Import WebSocket
from websocket import websocket_endpoint

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create the main app
app = FastAPI(title="MetaChat API", version="1.0.0")

# Create API router with /api prefix
api_router = APIRouter(prefix="/api")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@api_router.get("/")
async def root():
    return {"message": "MetaChat API is running!"}

# Include all routers
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(servers_router)
api_router.include_router(messages_router)
api_router.include_router(marketplace_router)

# Add API router to main app
app.include_router(api_router)

# WebSocket endpoint for real-time chat
@app.websocket("/ws/chat/{channel_id}")
async def websocket_chat(websocket: WebSocket, channel_id: str, user_id: str):
    await websocket_endpoint(websocket, channel_id, user_id)

# Startup event
@app.on_event("startup")
async def startup_db_client():
    """Initialize database connection on startup."""
    logger.info("Starting up MetaChat API...")
    await connect_to_mongo()
    logger.info("MetaChat API started successfully!")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_db_client():
    """Close database connection on shutdown."""
    logger.info("Shutting down MetaChat API...")
    await close_mongo_connection()
    logger.info("MetaChat API shut down successfully!")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)