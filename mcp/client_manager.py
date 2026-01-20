"""
MCP Client Manager - manages all MCP server connections
"""
from typing import Dict, Optional
from dataclasses import dataclass

from app.config import settings
from mcp.base_client import BaseMCPClient, MCPToolResult
from mcp.clients.grep_app import GrepAppClient
from mcp.clients.context7 import Context7Client
from mcp.clients.exa import ExaClient


@dataclass
class ToolCall:
    """Represents a tool call request"""
    server: str
    tool: str
    arguments: dict
    id: str = ""


class MCPClientManager:
    """
    Manages all MCP client connections.
    Singleton pattern for app-wide access.
    """
    
    def __init__(self):
        self._clients: Dict[str, BaseMCPClient] = {}
        self._initialized = False
    
    async def initialize(self) -> None:
        """Initialize all MCP clients"""
        print("  Initializing MCP clients...")
        
        # grep_app - HTTP client (optional)
        try:
            self._clients["grep_app"] = GrepAppClient(settings.GREP_APP_URL)
            await self._clients["grep_app"].initialize()
        except Exception as e:
            print(f"  ⚠️  grep_app client failed to initialize: {e}")
        
        # context7 - stdio client (optional, may fail)
        if settings.CONTEXT7_API_KEY and settings.CONTEXT7_API_KEY != "your-context7-api-key":
            try:
                self._clients["context7"] = Context7Client(settings.CONTEXT7_API_KEY)
                await self._clients["context7"].initialize()
            except Exception as e:
                print(f"  ⚠️  context7 client failed to initialize: {e}")
        
        # exa - stdio client (optional, may fail)
        if settings.EXA_API_KEY and settings.EXA_API_KEY != "your-exa-api-key":
            try:
                self._clients["exa"] = ExaClient(settings.EXA_API_KEY)
                await self._clients["exa"].initialize()
            except Exception as e:
                print(f"  ⚠️  exa client failed to initialize: {e}")
        
        self._initialized = True
        
        # Warn if no clients are available
        if not self._clients:
            print(f"  ⚠️  Warning: No MCP clients initialized. The agent will work with limited functionality.")
    
    async def shutdown(self) -> None:
        """Shutdown all MCP clients"""
        for name, client in self._clients.items():
            try:
                await client.shutdown()
                print(f"  ✅ {name} client shutdown")
            except Exception as e:
                print(f"  ⚠️ {name} shutdown error: {e}")
        
        self._clients.clear()
        self._initialized = False
    
    def get_client(self, server: str) -> Optional[BaseMCPClient]:
        """Get a specific MCP client"""
        return self._clients.get(server)
    
    def is_available(self, server: str) -> bool:
        """Check if a server is available"""
        return server in self._clients
    
    def list_servers(self) -> list[str]:
        """List available server names"""
        return list(self._clients.keys())
    
    async def call_tool(
        self,
        server: str,
        tool: str,
        arguments: dict
    ) -> MCPToolResult:
        """
        Call a tool on a specific MCP server
        """
        client = self._clients.get(server)
        
        if not client:
            return MCPToolResult(
                server=server,
                tool=tool,
                success=False,
                data=None,
                raw_text="",
                error=f"Server '{server}' not found",
                latency_ms=0,
            )
        
        result = await client.call_tool(tool, arguments)
        
        # Log the call
        print(f"  📡 {server}.{tool} -> {'✓' if result.success else '✗'} ({result.latency_ms}ms)")
        
        return result
    
    async def call_tools_parallel(
        self,
        calls: list[ToolCall]
    ) -> Dict[str, MCPToolResult]:
        """
        Execute multiple tool calls in parallel
        """
        import asyncio
        
        async def execute_call(call: ToolCall) -> tuple[str, MCPToolResult]:
            result = await self.call_tool(call.server, call.tool, call.arguments)
            return call.id or f"{call.server}.{call.tool}", result
        
        tasks = [execute_call(call) for call in calls]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        return {
            key: result if not isinstance(result, Exception) else MCPToolResult(
                server="unknown",
                tool="unknown",
                success=False,
                data=None,
                raw_text="",
                error=str(result),
                latency_ms=0,
            )
            for key, result in results
        }
    
    async def health_check(self) -> Dict[str, bool]:
        """Check health of all MCP servers"""
        health = {}
        for name, client in self._clients.items():
            health[name] = await client.health_check()
        return health


# Global singleton instance
mcp_manager = MCPClientManager()
