"""
Base MCP client interface
"""
from abc import ABC, abstractmethod
from typing import Any, Optional
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class MCPToolResult:
    """Normalized result from MCP tool call"""
    server: str
    tool: str
    success: bool
    data: Any
    raw_text: str
    error: Optional[str] = None
    latency_ms: int = 0
    timestamp: datetime = field(default_factory=datetime.utcnow)


class BaseMCPClient(ABC):
    """Abstract base class for MCP clients"""
    
    def __init__(self, name: str):
        self.name = name
        self._initialized = False
    
    @abstractmethod
    async def initialize(self) -> None:
        """Initialize the client connection"""
        pass
    
    @abstractmethod
    async def shutdown(self) -> None:
        """Shutdown the client connection"""
        pass
    
    @abstractmethod
    async def call_tool(self, tool_name: str, arguments: dict) -> MCPToolResult:
        """Call an MCP tool"""
        pass
    
    @abstractmethod
    async def list_tools(self) -> list[dict]:
        """List available tools"""
        pass
    
    async def health_check(self) -> bool:
        """Check if the server is healthy"""
        try:
            await self.list_tools()
            return True
        except Exception:
            return False
