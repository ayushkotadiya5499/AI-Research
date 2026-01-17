"""
grep_app MCP client - HTTP transport
Connects to local grep_app server for code search
"""
import time
import httpx
from typing import Any

from mcp.base_client import BaseMCPClient, MCPToolResult


class GrepAppClient(BaseMCPClient):
    """HTTP-based MCP client for grep_app server"""
    
    def __init__(self, base_url: str):
        super().__init__("grep_app")
        self.base_url = base_url
        self.endpoint = base_url
        self.http_client: httpx.AsyncClient = None
        self._request_id = 0
    
    async def initialize(self) -> None:
        """Initialize HTTP client"""
        self.http_client = httpx.AsyncClient(timeout=30.0)
        self._initialized = True
        print(f"  ✅ grep_app client connected to {self.base_url}")
    
    async def shutdown(self) -> None:
        """Close HTTP client"""
        if self.http_client:
            await self.http_client.aclose()
        self._initialized = False
    
    async def call_tool(self, tool_name: str, arguments: dict) -> MCPToolResult:
        """Call grep_app tool via HTTP"""
        self._request_id += 1
        start_time = time.time()
        
        request_payload = {
            "jsonrpc": "2.0",
            "id": self._request_id,
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments
            }
        }
        
        try:
            response = await self.http_client.post(
                self.endpoint,
                json=request_payload,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            
            latency_ms = int((time.time() - start_time) * 1000)
            rpc_response = response.json()
            
            if "error" in rpc_response:
                return MCPToolResult(
                    server=self.name,
                    tool=tool_name,
                    success=False,
                    data=None,
                    raw_text="",
                    error=rpc_response["error"].get("message", "Unknown error"),
                    latency_ms=latency_ms,
                )
            
            result = rpc_response.get("result", {})
            raw_text = self._extract_text(result)
            
            return MCPToolResult(
                server=self.name,
                tool=tool_name,
                success=True,
                data=result,
                raw_text=raw_text,
                latency_ms=latency_ms,
            )
            
        except httpx.TimeoutException:
            latency_ms = int((time.time() - start_time) * 1000)
            return MCPToolResult(
                server=self.name,
                tool=tool_name,
                success=False,
                data=None,
                raw_text="",
                error="Request timed out",
                latency_ms=latency_ms,
            )
        except Exception as e:
            latency_ms = int((time.time() - start_time) * 1000)
            return MCPToolResult(
                server=self.name,
                tool=tool_name,
                success=False,
                data=None,
                raw_text="",
                error=str(e),
                latency_ms=latency_ms,
            )
    
    async def list_tools(self) -> list[dict]:
        """List available tools from grep_app"""
        self._request_id += 1
        
        request_payload = {
            "jsonrpc": "2.0",
            "id": self._request_id,
            "method": "tools/list",
            "params": {}
        }
        
        response = await self.http_client.post(
            self.endpoint,
            json=request_payload,
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        
        rpc_response = response.json()
        return rpc_response.get("result", {}).get("tools", [])
    
    def _extract_text(self, result: dict) -> str:
        """Extract text content from MCP response"""
        content = result.get("content", [])
        texts = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                texts.append(item.get("text", ""))
        return "\n".join(texts)
    
    # Convenience methods
    async def search_code(self, query: str, regex: bool = False, max_results: int = 20) -> MCPToolResult:
        """Search code in repositories"""
        return await self.call_tool("search_code", {
            "query": query,
            "regex": regex,
            "maxResults": max_results,
        })
