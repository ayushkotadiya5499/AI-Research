"""
Memory Routes - Manage long-term memory via Context7
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

from app.dependencies import get_mcp_manager
from mcp.client_manager import MCPClientManager

router = APIRouter(prefix="/memory", tags=["memory"])


# ============== Schemas ==============

class MemoryStore(BaseModel):
    content: str = Field(..., min_length=1, max_length=10000)
    namespace: Optional[str] = "default"
    metadata: Optional[dict] = None


class MemorySearch(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)
    namespace: Optional[str] = "default"
    limit: int = Field(default=10, ge=1, le=100)


class MemoryResponse(BaseModel):
    success: bool
    message: str
    data: Optional[dict] = None


# ============== Routes ==============

@router.post("/store", response_model=MemoryResponse)
async def store_memory(
    data: MemoryStore,
    mcp_manager: MCPClientManager = Depends(get_mcp_manager),
):
    """
    Store information in long-term memory
    """
    context7 = mcp_manager.get_client("context7")
    if not context7:
        raise HTTPException(
            status_code=503,
            detail="Context7 memory service not available"
        )
    
    try:
        result = await context7.call_tool(
            "store_memory",
            {
                "content": data.content,
                "namespace": data.namespace,
                "metadata": data.metadata or {},
            }
        )
        
        if result.success:
            return MemoryResponse(
                success=True,
                message="Memory stored successfully",
                data=result.data,
            )
        else:
            return MemoryResponse(
                success=False,
                message=result.error or "Failed to store memory",
            )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search", response_model=MemoryResponse)
async def search_memory(
    data: MemorySearch,
    mcp_manager: MCPClientManager = Depends(get_mcp_manager),
):
    """
    Search through long-term memory
    """
    context7 = mcp_manager.get_client("context7")
    if not context7:
        raise HTTPException(
            status_code=503,
            detail="Context7 memory service not available"
        )
    
    try:
        result = await context7.call_tool(
            "search_memory",
            {
                "query": data.query,
                "namespace": data.namespace,
                "limit": data.limit,
            }
        )
        
        if result.success:
            return MemoryResponse(
                success=True,
                message=f"Found {len(result.data.get('results', []))} memories",
                data=result.data,
            )
        else:
            return MemoryResponse(
                success=False,
                message=result.error or "Search failed",
            )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/namespaces")
async def list_namespaces(
    mcp_manager: MCPClientManager = Depends(get_mcp_manager),
):
    """
    List available memory namespaces
    """
    context7 = mcp_manager.get_client("context7")
    if not context7:
        raise HTTPException(
            status_code=503,
            detail="Context7 memory service not available"
        )
    
    try:
        result = await context7.call_tool("list_namespaces", {})
        
        if result.success:
            return {
                "namespaces": result.data.get("namespaces", []),
            }
        else:
            return {"namespaces": ["default"]}
    
    except Exception:
        # Fallback if list_namespaces isn't available
        return {"namespaces": ["default"]}


@router.delete("/{namespace}")
async def clear_namespace(
    namespace: str,
    mcp_manager: MCPClientManager = Depends(get_mcp_manager),
):
    """
    Clear all memories in a namespace
    """
    context7 = mcp_manager.get_client("context7")
    if not context7:
        raise HTTPException(
            status_code=503,
            detail="Context7 memory service not available"
        )
    
    try:
        result = await context7.call_tool(
            "clear_namespace",
            {"namespace": namespace}
        )
        
        if result.success:
            return {
                "status": "cleared",
                "namespace": namespace,
            }
        else:
            raise HTTPException(
                status_code=500,
                detail=result.error or "Failed to clear namespace"
            )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
