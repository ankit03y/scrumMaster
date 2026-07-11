"""
FastAPI application entry point for the Enterprise AI Platform.
Provides REST APIs and WebSocket endpoints for agent interactions.
"""
from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect, Request, Body
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import Dict, List, Optional
from pydantic import BaseModel
import structlog
import asyncio
import os

from config.settings import get_settings, Settings
from domain.entities import Conversation, Agent as AgentEntity
from agents.base_agent import AgentContext
from agents.scrum_master_agent import create_scrum_master_agent
from core.orchestrator import AgentOrchestrator, EventBus, AgentRegistry
from api.security.rbac import get_current_user, User

logger = structlog.get_logger()


# Global instances (will be initialized in lifespan)
event_bus: EventBus | None = None
orchestrator: AgentOrchestrator | None = None
agent_registry: AgentRegistry | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown."""
    global event_bus, orchestrator, agent_registry
    
    logger.info("starting_enterprise_ai_platform")
    
    # Initialize components
    settings = get_settings()
    
    # Create event bus
    event_bus = EventBus()
    
    # Create agent registry
    agent_registry = AgentRegistry()
    
    # TODO: Initialize repositories (database, redis, etc.)
    # For now, we'll use mock/stub implementations
    from infrastructure.mock_repositories import (
        MockAgentRepository,
        MockConversationRepository,
        MockMemoryRepository
    )
    
    agent_repo = MockAgentRepository()
    conversation_repo = MockConversationRepository()
    memory_repo = MockMemoryRepository()
    
    # Create orchestrator
    orchestrator = AgentOrchestrator(
        agent_repository=agent_repo,
        conversation_repository=conversation_repo,
        memory_repository=memory_repo,
        event_bus=event_bus
    )
    
    # Register MVP agents
    scrum_master = create_scrum_master_agent()
    await orchestrator.register_agent(scrum_master.get_entity(), scrum_master)
    agent_registry.register(
        scrum_master.agent_id,
        "scrum_master",
        scrum_master.capabilities,
        scrum_master
    )
    
    logger.info("platform_initialized", agents_registered=1)
    
    yield
    
    # Shutdown
    logger.info("shutting_down_enterprise_ai_platform")
    # Cleanup resources here


# Create FastAPI app
app = FastAPI(
    title="Enterprise AI Agent Platform",
    description="A modular, configurable platform hosting multiple AI agents that collaborate through a common orchestration layer.",
    version="0.1.0",
    lifespan=lifespan
)

# Get allowed origins from environment - restrict in production
allowed_origins = os.getenv("ALLOWED_ORIGINS", "").split(",")
if not allowed_origins or allowed_origins == [""]:
    allowed_origins = ["http://localhost:3000", "http://localhost:8080"]  # Default dev origins

# Add CORS middleware with restricted origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint with platform information."""
    return {
        "name": "Enterprise AI Agent Platform",
        "version": "0.1.0",
        "status": "running",
        "description": "AI Agent Platform implementing BRD requirements"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/agents")
async def list_agents():
    """List all registered agents."""
    if not agent_registry:
        raise HTTPException(status_code=503, detail="Platform not initialized")
    
    agents = agent_registry.list_all()
    return {
        "agents": [
            {
                "id": agent["id"],
                "name": agent["type"],
                "capabilities": agent["capabilities"]
            }
            for agent in agents
        ]
    }


class ChatRequest(BaseModel):
    message: str
    agent_type: Optional[str] = None

@app.post("/chat/{user_id}")
async def chat(user_id: str, request_body: ChatRequest, current_user: User = Depends(get_current_user)):
    """
    Send a message to an AI agent.
    
    - **user_id**: Unique identifier for the user
    - **message**: The message content (in request body)
    - **agent_type**: Optional specific agent type to route to
    """
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Platform not initialized")
    
    try:
        response = await orchestrator.route_request(
            user_id=user_id,
            message=request_body.message,
            agent_type=request_body.agent_type
        )
        
        return {
            "success": True,
            "response": response,
            "user_id": user_id,
            "conversation_id": "conv_123"  # TODO: Return actual conversation ID from orchestrator
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail="Invalid request")
    except Exception as e:
        logger.exception("chat_error", error="Internal error occurred")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    """WebSocket endpoint for real-time conversations."""
    await websocket.accept()
    logger.info("websocket_connected", user_id=user_id)
    
    try:
        while True:
            data = await websocket.receive_text()
            
            if not orchestrator:
                await websocket.send_json({"error": "Platform not initialized"})
                continue
            
            try:
                response = await orchestrator.route_request(
                    user_id=user_id,
                    message=data
                )
                
                await websocket.send_json({
                    "success": True,
                    "response": response
                })
            except Exception as e:
                logger.exception("websocket_error", error=str(e))
                await websocket.send_json({
                    "success": False,
                    "error": str(e)
                })
    
    except WebSocketDisconnect:
        logger.info("websocket_disconnected", user_id=user_id)
    except Exception as e:
        logger.exception("websocket_error", error=str(e))


@app.get("/conversations/{user_id}")
async def get_user_conversations(user_id: str):
    """Get all conversations for a user."""
    # TODO: Implement with actual repository
    return {
        "conversations": [],
        "user_id": user_id
    }


@app.post("/standup/start")
async def start_standup(user_id: str, current_user: User = Depends(get_current_user)):
    """Start a daily standup session."""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Platform not initialized")
    
    try:
        response = await orchestrator.route_request(
            user_id=user_id,
            message="start standup",
            agent_type="scrum_master"
        )
        
        return {
            "success": True,
            "response": response,
            "conversation_id": "conv_standup_123"  # TODO: Return actual conversation ID
        }
    except Exception as e:
        logger.exception("standup_start_error", error="Internal error occurred")
        raise HTTPException(status_code=500, detail="Internal server error")


# Include additional routers here when created
# app.include_router(jira_router, prefix="/api/jira", tags=["Jira"])
# app.include_router(memory_router, prefix="/api/memory", tags=["Memory"])
# app.include_router(agents_router, prefix="/api/agents", tags=["Agents"])


if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
