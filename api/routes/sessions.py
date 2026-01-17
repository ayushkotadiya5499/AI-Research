"""
Session Routes - Manage chat sessions
"""
import uuid
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

from app.dependencies import get_db
from storage.database import AsyncSession
from storage.models import Session, Message

router = APIRouter(prefix="/sessions", tags=["sessions"])


# ============== Schemas ==============

class SessionCreate(BaseModel):
    title: Optional[str] = None


class SessionUpdate(BaseModel):
    title: Optional[str] = None
    is_archived: Optional[bool] = None


class SessionResponse(BaseModel):
    id: str
    title: str
    is_archived: bool
    created_at: datetime
    updated_at: Optional[datetime]
    message_count: int = 0


# ============== Routes ==============

@router.get("")
async def list_sessions(
    limit: int = 20,
    offset: int = 0,
    include_archived: bool = False,
    db: AsyncSession = Depends(get_db),
):
    """
    List all sessions
    """
    query = Session.__table__.select()
    
    if not include_archived:
        query = query.where(Session.is_archived == False)
    
    query = query.order_by(Session.updated_at.desc()).limit(limit).offset(offset)
    
    result = await db.execute(query)
    sessions = result.fetchall()
    
    return {
        "sessions": [
            {
                "id": s.id,
                "title": s.title,
                "is_archived": s.is_archived,
                "created_at": s.created_at.isoformat() if s.created_at else None,
                "updated_at": s.updated_at.isoformat() if s.updated_at else None,
            }
            for s in sessions
        ],
        "total": len(sessions),
    }


@router.post("", response_model=SessionResponse)
async def create_session(
    data: SessionCreate,
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new session
    """
    session_id = str(uuid.uuid4())
    now = datetime.utcnow()
    
    new_session = Session(
        id=session_id,
        title=data.title or "New Conversation",
        is_archived=False,
        created_at=now,
        updated_at=now,
    )
    db.add(new_session)
    await db.commit()
    
    return SessionResponse(
        id=session_id,
        title=new_session.title,
        is_archived=False,
        created_at=now,
        updated_at=now,
        message_count=0,
    )


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Get a specific session
    """
    result = await db.execute(
        Session.__table__.select().where(Session.id == session_id)
    )
    session = result.fetchone()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get message count
    msg_result = await db.execute(
        Message.__table__.select().where(Message.session_id == session_id)
    )
    message_count = len(msg_result.fetchall())
    
    return SessionResponse(
        id=session.id,
        title=session.title,
        is_archived=session.is_archived,
        created_at=session.created_at,
        updated_at=session.updated_at,
        message_count=message_count,
    )


@router.patch("/{session_id}", response_model=SessionResponse)
async def update_session(
    session_id: str,
    data: SessionUpdate,
    db: AsyncSession = Depends(get_db),
):
    """
    Update a session
    """
    result = await db.execute(
        Session.__table__.select().where(Session.id == session_id)
    )
    session = result.fetchone()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Build update values
    update_values = {"updated_at": datetime.utcnow()}
    if data.title is not None:
        update_values["title"] = data.title
    if data.is_archived is not None:
        update_values["is_archived"] = data.is_archived
    
    await db.execute(
        Session.__table__.update()
        .where(Session.id == session_id)
        .values(**update_values)
    )
    await db.commit()
    
    # Get updated session
    result = await db.execute(
        Session.__table__.select().where(Session.id == session_id)
    )
    updated = result.fetchone()
    
    return SessionResponse(
        id=updated.id,
        title=updated.title,
        is_archived=updated.is_archived,
        created_at=updated.created_at,
        updated_at=updated.updated_at,
        message_count=0,
    )


@router.delete("/{session_id}")
async def delete_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Delete a session and all its messages
    """
    result = await db.execute(
        Session.__table__.select().where(Session.id == session_id)
    )
    session = result.fetchone()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Delete messages first
    await db.execute(
        Message.__table__.delete().where(Message.session_id == session_id)
    )
    
    # Delete session
    await db.execute(
        Session.__table__.delete().where(Session.id == session_id)
    )
    await db.commit()
    
    return {"status": "deleted", "session_id": session_id}


@router.post("/{session_id}/archive")
async def archive_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Archive a session
    """
    await db.execute(
        Session.__table__.update()
        .where(Session.id == session_id)
        .values(is_archived=True, updated_at=datetime.utcnow())
    )
    await db.commit()
    
    return {"status": "archived", "session_id": session_id}
