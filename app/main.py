"""
FastAPI application entry point
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from storage.database import init_db
from mcp.client_manager import mcp_manager
from api.routes import chat, sessions, memory, health, search


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    print("🚀 Starting AI Research Copilot...")
    
    # Initialize database
    await init_db()
    print("✅ Database initialized")
    
    # Initialize MCP clients
    await mcp_manager.initialize()
    print("✅ MCP clients initialized")
    
    yield
    
    # Shutdown
    print("🛑 Shutting down...")
    await mcp_manager.shutdown()
    print("✅ MCP clients shutdown complete")


app = FastAPI(
    title="AI Research Copilot",
    description="An intelligent research assistant for ML engineers",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(chat.router, prefix="/api", tags=["Chat"])
app.include_router(sessions.router, prefix="/api", tags=["Sessions"])
app.include_router(memory.router, prefix="/api", tags=["Memory"])
app.include_router(search.router, prefix="/api", tags=["Search"])


@app.get("/")
async def root():
    return {
        "name": "AI Research Copilot",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }
