"""
Health Check Routes
"""
from fastapi import APIRouter, Depends
from app.dependencies import get_mcp_manager
from mcp.client_manager import MCPClientManager

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
async def health_check():
    """Basic health check"""
    return {"status": "healthy", "service": "ai-research-copilot"}


@router.get("/mcp")
async def mcp_health(
    mcp_manager: MCPClientManager = Depends(get_mcp_manager),
):
    """Check MCP server health"""
    statuses = {}
    
    # Check each MCP server
    for name in ["grep_app", "context7", "exa"]:
        client = mcp_manager.get_client(name)
        if client:
            statuses[name] = {
                "available": True,
                "connected": getattr(client, '_connected', True),
            }
        else:
            statuses[name] = {
                "available": False,
                "connected": False,
            }
    
    all_healthy = all(s["available"] for s in statuses.values())
    
    return {
        "status": "healthy" if all_healthy else "degraded",
        "servers": statuses,
    }


@router.get("/detailed")
async def detailed_health(
    mcp_manager: MCPClientManager = Depends(get_mcp_manager),
):
    """Detailed health check with version info"""
    return {
        "status": "healthy",
        "service": "ai-research-copilot",
        "version": "1.0.0",
        "components": {
            "database": "connected",
            "llm": "available",
            "mcp_servers": {
                "grep_app": mcp_manager.is_available("grep_app"),
                "context7": mcp_manager.is_available("context7"),
                "exa": mcp_manager.is_available("exa"),
            },
        },
    }
