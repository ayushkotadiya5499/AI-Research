"""
Search Routes - Direct tool invocation endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

from app.dependencies import get_mcp_manager
from mcp.client_manager import MCPClientManager

router = APIRouter(prefix="/search", tags=["search"])


# ============== Schemas ==============

class CodeSearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    repository: Optional[str] = None
    language: Optional[str] = None
    max_results: int = Field(default=20, ge=1, le=100)


class WebSearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    num_results: int = Field(default=10, ge=1, le=50)
    type: str = Field(default="auto", pattern="^(auto|paper|news|general)$")


class SearchResponse(BaseModel):
    success: bool
    server: str
    tool: str
    results: Optional[dict] = None
    error: Optional[str] = None
    latency_ms: int


# ============== Routes ==============

@router.post("/code", response_model=SearchResponse)
async def search_code(
    request: CodeSearchRequest,
    mcp_manager: MCPClientManager = Depends(get_mcp_manager),
):
    """
    Search code using grep.app via grep_app MCP server
    """
    grep_app = mcp_manager.get_client("grep_app")
    if not grep_app:
        raise HTTPException(
            status_code=503,
            detail="grep_app code search service not available"
        )
    
    params = {"query": request.query}
    if request.repository:
        params["repository"] = request.repository
    if request.language:
        params["language"] = request.language
    if request.max_results:
        params["max_results"] = request.max_results
    
    result = await grep_app.call_tool("search_code", params)
    
    return SearchResponse(
        success=result.success,
        server="grep_app",
        tool="search_code",
        results=result.data if result.success else None,
        error=result.error,
        latency_ms=result.latency_ms,
    )


@router.post("/web", response_model=SearchResponse)
async def search_web(
    request: WebSearchRequest,
    mcp_manager: MCPClientManager = Depends(get_mcp_manager),
):
    """
    Search the web using Exa MCP server
    """
    exa = mcp_manager.get_client("exa")
    if not exa:
        raise HTTPException(
            status_code=503,
            detail="Exa web search service not available"
        )
    
    result = await exa.call_tool(
        "web_search",
        {
            "query": request.query,
            "num_results": request.num_results,
            "type": request.type,
        }
    )
    
    return SearchResponse(
        success=result.success,
        server="exa",
        tool="web_search",
        results=result.data if result.success else None,
        error=result.error,
        latency_ms=result.latency_ms,
    )


@router.post("/papers", response_model=SearchResponse)
async def search_papers(
    request: WebSearchRequest,
    mcp_manager: MCPClientManager = Depends(get_mcp_manager),
):
    """
    Search research papers using Exa MCP server
    """
    exa = mcp_manager.get_client("exa")
    if not exa:
        raise HTTPException(
            status_code=503,
            detail="Exa research service not available"
        )
    
    result = await exa.call_tool(
        "search_papers",
        {
            "query": request.query,
            "num_results": request.num_results,
        }
    )
    
    return SearchResponse(
        success=result.success,
        server="exa",
        tool="search_papers",
        results=result.data if result.success else None,
        error=result.error,
        latency_ms=result.latency_ms,
    )


@router.get("/tools")
async def list_available_tools(
    mcp_manager: MCPClientManager = Depends(get_mcp_manager),
):
    """
    List all available search tools from MCP servers
    """
    tools = []
    
    if mcp_manager.is_available("grep_app"):
        tools.append({
            "name": "search_code",
            "server": "grep_app",
            "description": "Search code across GitHub repositories",
        })
    
    if mcp_manager.is_available("exa"):
        tools.extend([
            {
                "name": "web_search",
                "server": "exa",
                "description": "Search the web for information",
            },
            {
                "name": "search_papers",
                "server": "exa",
                "description": "Search academic papers and research",
            },
        ])
    
    if mcp_manager.is_available("context7"):
        tools.extend([
            {
                "name": "store_memory",
                "server": "context7",
                "description": "Store information in long-term memory",
            },
            {
                "name": "search_memory",
                "server": "context7",
                "description": "Search through stored memories",
            },
        ])
    
    return {"tools": tools, "count": len(tools)}
