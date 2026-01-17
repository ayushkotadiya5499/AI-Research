"""
context7 MCP client - stdio transport
Connects to context7 server for long-term memory
"""
import os
import sys
import json
import time
import asyncio
from typing import Any, Optional

from mcp.base_client import BaseMCPClient, MCPToolResult


class Context7Client(BaseMCPClient):
    """Stdio-based MCP client for context7 memory server"""
    
    def __init__(self, api_key: str):
        super().__init__("context7")
        self.api_key = api_key
        self.process: Optional[asyncio.subprocess.Process] = None
        self._request_id = 0
        self._lock = asyncio.Lock()
    
    async def initialize(self) -> None:
        """Spawn context7 subprocess"""
        try:
            # Determine npx command based on OS
            npx_cmd = "npx.cmd" if sys.platform == "win32" else "npx"
            
            self.process = await asyncio.create_subprocess_exec(
                npx_cmd,
                "-y",
                "@upstash/context7-mcp",
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env={**os.environ, "CONTEXT7_API_KEY": self.api_key}
            )
            
            # Send initialization handshake
            await self._initialize_protocol()
            self._initialized = True
            print(f"  ✅ context7 client initialized (subprocess)")
            
        except Exception as e:
            print(f"  ⚠️ context7 client failed to initialize: {e}")
            self._initialized = False
    
    async def _initialize_protocol(self) -> None:
        """Send MCP initialization handshake"""
        init_request = {
            "jsonrpc": "2.0",
            "id": 0,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "research-copilot",
                    "version": "1.0.0"
                }
            }
        }
        
        await self._send_request(init_request)
        
        # Send initialized notification
        notification = {
            "jsonrpc": "2.0",
            "method": "notifications/initialized"
        }
        await self._send_notification(notification)
    
    async def _send_request(self, request: dict) -> dict:
        """Send JSON-RPC request and wait for response"""
        async with self._lock:
            message = json.dumps(request) + "\n"
            self.process.stdin.write(message.encode())
            await self.process.stdin.drain()
            
            # Read response
            response_line = await asyncio.wait_for(
                self.process.stdout.readline(),
                timeout=30.0
            )
            
            if not response_line:
                raise ConnectionError("Process closed unexpectedly")
            
            return json.loads(response_line.decode())
    
    async def _send_notification(self, notification: dict) -> None:
        """Send notification (no response expected)"""
        async with self._lock:
            message = json.dumps(notification) + "\n"
            self.process.stdin.write(message.encode())
            await self.process.stdin.drain()
    
    async def shutdown(self) -> None:
        """Terminate subprocess"""
        if self.process:
            self.process.terminate()
            try:
                await asyncio.wait_for(self.process.wait(), timeout=5.0)
            except asyncio.TimeoutError:
                self.process.kill()
        self._initialized = False
    
    async def call_tool(self, tool_name: str, arguments: dict) -> MCPToolResult:
        """Call context7 tool via stdio"""
        if not self._initialized:
            return MCPToolResult(
                server=self.name,
                tool=tool_name,
                success=False,
                data=None,
                raw_text="",
                error="Client not initialized",
                latency_ms=0,
            )
        
        self._request_id += 1
        start_time = time.time()
        
        request = {
            "jsonrpc": "2.0",
            "id": self._request_id,
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments
            }
        }
        
        try:
            response = await asyncio.wait_for(
                self._send_request(request),
                timeout=60.0
            )
            
            latency_ms = int((time.time() - start_time) * 1000)
            
            if "error" in response:
                return MCPToolResult(
                    server=self.name,
                    tool=tool_name,
                    success=False,
                    data=None,
                    raw_text="",
                    error=response["error"].get("message", "Unknown error"),
                    latency_ms=latency_ms,
                )
            
            result = response.get("result", {})
            raw_text = self._extract_text(result)
            
            return MCPToolResult(
                server=self.name,
                tool=tool_name,
                success=True,
                data=result,
                raw_text=raw_text,
                latency_ms=latency_ms,
            )
            
        except asyncio.TimeoutError:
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
        """List available tools"""
        if not self._initialized:
            return []
        
        self._request_id += 1
        request = {
            "jsonrpc": "2.0",
            "id": self._request_id,
            "method": "tools/list",
            "params": {}
        }
        
        response = await self._send_request(request)
        return response.get("result", {}).get("tools", [])
    
    def _extract_text(self, result: dict) -> str:
        """Extract text content from MCP response"""
        content = result.get("content", [])
        texts = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                texts.append(item.get("text", ""))
        return "\n".join(texts)
    
    # Convenience methods
    async def store_memory(self, content: str, metadata: dict = None) -> MCPToolResult:
        """Store information in memory"""
        return await self.call_tool("store", {
            "content": content,
            "metadata": metadata or {}
        })
    
    async def search_memory(self, query: str, limit: int = 5) -> MCPToolResult:
        """Search for relevant memories"""
        return await self.call_tool("search", {
            "query": query,
            "limit": limit
        })
