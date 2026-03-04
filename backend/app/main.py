"""Dribble AI - FastAPI Application Entry Point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import engine, Base
from app.routers import auth, students, activities, drift, placement
from app.routers import recommendations, risks, chat, admin, websocket, integrations

# Configure logging
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    logger.info("🏀 Dribble AI starting up...")
    Base.metadata.create_all(bind=engine)
    logger.info("✅ Database tables created/verified")
    yield
    logger.info("🛑 Dribble AI shutting down...")


app = FastAPI(
    title="Dribble AI",
    description="Intelligent Placement Readiness Tracking Platform with AI Agents",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(students.router)
app.include_router(activities.router)
app.include_router(drift.router)
app.include_router(placement.router)
app.include_router(recommendations.router)
app.include_router(risks.router)
app.include_router(chat.router)
app.include_router(admin.router)
app.include_router(websocket.router)
app.include_router(integrations.router)


@app.get("/health", tags=["Health"])
def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "Dribble AI", "version": "1.0.0"}


@app.get("/", tags=["Root"])
def root():
    """Root endpoint."""
    return {
        "message": "Welcome to Dribble AI 🏀",
        "description": "Intelligent Placement Readiness Tracking Platform",
        "docs": "/docs",
        "health": "/health",
    }
