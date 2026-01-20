"""
Chat Routes - Main conversation endpoints
"""
import uuid
import json
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Optional

from app.dependencies import get_agent, get_db
from agent.orchestrator import AgentOrchestrator
from storage.database import AsyncSession
from storage.models import Session, Message

router = APIRouter(prefix="/chat", tags=["chat"])


# ============== Schemas ==============

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=10000)
    session_id: Optional[str] = None
    stream: bool = False


class ChatResponse(BaseModel):
    session_id: str
    message_id: str
    response: str
    citations: list[dict] = []
    tool_calls: list[dict] = []
    model: Optional[str] = None
    usage: Optional[dict] = None


# ============== Routes ==============

@router.post("", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    agent: AgentOrchestrator = Depends(get_agent),
    db: AsyncSession = Depends(get_db),
):
    """
    Send a message and get a response (non-streaming)
    """
    # Get or create session
    session_id = request.session_id
    if not session_id:
        session_id = str(uuid.uuid4())
        new_session = Session(
            id=session_id,
            title=request.message[:50] + "..." if len(request.message) > 50 else request.message,
        )
        db.add(new_session)
        await db.commit()
    
    # Check session exists
    result = await db.execute(
        Session.__table__.select().where(Session.id == session_id)
    )
    if not result.fetchone():
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Process message
    try:
        response = await agent.process_message(
            session_id=session_id,
            user_message=request.message,
        )
    except ValueError as e:
        # Configuration/validation errors
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # Log the full error for debugging
        import traceback
        print(f"❌ Chat error: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Error processing message: {str(e)}")
    
    return ChatResponse(
        session_id=session_id,
        message_id=str(uuid.uuid4()),
        response=response["response"],
        citations=response.get("citations", []),
        tool_calls=response.get("tool_calls", []),
        model=response.get("model"),
        usage=response.get("usage"),
    )


@router.post("/stream")
async def chat_stream(
    request: ChatRequest,
    agent: AgentOrchestrator = Depends(get_agent),
    db: AsyncSession = Depends(get_db),
):
    """
    Send a message and get a streaming response (SSE)
    """
    # Get or create session
    session_id = request.session_id
    if not session_id:
        session_id = str(uuid.uuid4())
        new_session = Session(
            id=session_id,
            title=request.message[:50] + "..." if len(request.message) > 50 else request.message,
        )
        db.add(new_session)
        await db.commit()
    
    async def event_generator():
        try:
            async for event in agent.process_message_stream(
                session_id=session_id,
                user_message=request.message,
            ):
                yield f"data: {json.dumps(event)}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'error': str(e)})}\n\n"
        finally:
            yield "data: [DONE]\n\n"
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )


@router.websocket("/ws/{session_id}")
async def websocket_chat(
    websocket: WebSocket,
    session_id: str,
    agent: AgentOrchestrator = Depends(get_agent),
):
    """
    WebSocket endpoint for real-time chat
    """
    await websocket.accept()
    
    try:
        while True:
            # Receive message
            data = await websocket.receive_json()
            message = data.get("message", "")
            
            if not message:
                await websocket.send_json({
                    "type": "error",
                    "error": "Empty message",
                })
                continue
            
            # Stream response
            try:
                async for event in agent.process_message_stream(
                    session_id=session_id,
                    user_message=message,
                ):
                    await websocket.send_json(event)
            except Exception as e:
                await websocket.send_json({
                    "type": "error",
                    "error": str(e),
                })
    
    except WebSocketDisconnect:
        pass  # Client disconnected
    except Exception as e:
        await websocket.close(code=1000, reason=str(e))


@router.get("/{session_id}/messages")
async def get_messages(
    session_id: str,
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """
    Get messages for a session
    """
    result = await db.execute(
        Message.__table__.select()
        .where(Message.session_id == session_id)
        .order_by(Message.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    messages = result.fetchall()
    
    return {
        "session_id": session_id,
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "created_at": m.created_at.isoformat() if m.created_at else None,
            }
            for m in reversed(messages)
        ],
        "total": len(messages),
    }
