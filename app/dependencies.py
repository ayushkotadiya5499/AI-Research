"""
Dependency injection for FastAPI
"""
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession

from storage.database import async_session
from mcp.client_manager import mcp_manager
from agent.orchestrator import AgentOrchestrator
from llm.client import LLMClient


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Get database session"""
    async with async_session() as session:
        yield session


def get_mcp_manager():
    """Get MCP client manager"""
    return mcp_manager


def get_agent() -> AgentOrchestrator:
    """Get agent orchestrator"""
    llm_client = LLMClient()
    return AgentOrchestrator(mcp_manager, llm_client)
