from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from models.db_models import Conversation, Message
from services.auth_service import get_current_user
from pydantic import BaseModel
import json

router = APIRouter(prefix="/api/conversations", tags=["Conversations"])

class ChatUpdateTitle(BaseModel):
    title: str

class ChatItem(BaseModel):
    id: str
    title: str
    is_pinned: bool
    created_at: str
    
class MessageItem(BaseModel):
    id: str
    role: str
    content: str
    sources: Optional[list] = None
    suggestions: Optional[list] = None
    created_at: str

class ChatDetail(BaseModel):
    id: str
    title: str
    is_pinned: bool
    messages: List[MessageItem]

@router.get("", response_model=List[ChatItem])
def get_conversations(
    q: Optional[str] = None,
    db: Session = Depends(get_db), 
    user_id: str = Depends(get_current_user)
):
    """Get all conversations for the user, ordered by pinned first, then by updated_at."""
    query = db.query(Conversation).filter(Conversation.user_id == user_id)
    
    if q:
        # Search in title or in message contents
        search_term = f"%{q}%"
        query = query.filter(
            (Conversation.title.ilike(search_term)) |
            (Conversation.messages.any(Message.content.ilike(search_term)))
        )
        
    conversations = query.order_by(Conversation.is_pinned.desc(), Conversation.updated_at.desc()).all()
    
    return [
        ChatItem(
            id=c.id,
            title=c.title,
            is_pinned=c.is_pinned,
            created_at=c.created_at.isoformat()
        ) for c in conversations
    ]

@router.get("/{conversation_id}", response_model=ChatDetail)
def get_conversation_history(conversation_id: str, db: Session = Depends(get_db), user_id: str = Depends(get_current_user)):
    """Get full message history for a specific conversation."""
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id, Conversation.user_id == user_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
        
    messages_out = []
    for msg in conversation.messages:
        # Parse JSON stored arrays if present
        sources = json.loads(msg.sources) if msg.sources else []
        suggestions = json.loads(msg.suggestions) if msg.suggestions else []
        
        messages_out.append(MessageItem(
            id=msg.id,
            role=msg.role,
            content=msg.content,
            sources=sources,
            suggestions=suggestions,
            created_at=msg.created_at.isoformat()
        ))
        
    return ChatDetail(
        id=conversation.id,
        title=conversation.title,
        is_pinned=conversation.is_pinned,
        messages=messages_out
    )

@router.post("/{conversation_id}/pin")
def toggle_pin(conversation_id: str, db: Session = Depends(get_db), user_id: str = Depends(get_current_user)):
    """Toggle the pin status of a conversation."""
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id, Conversation.user_id == user_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
        
    conversation.is_pinned = not conversation.is_pinned
    db.commit()
    return {"status": "success", "is_pinned": conversation.is_pinned}

@router.put("/{conversation_id}/title")
def rename_conversation(conversation_id: str, data: ChatUpdateTitle, db: Session = Depends(get_db), user_id: str = Depends(get_current_user)):
    """Rename a conversation."""
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id, Conversation.user_id == user_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
        
    conversation.title = data.title
    db.commit()
    return {"status": "success", "title": conversation.title}

@router.delete("/{conversation_id}")
def delete_conversation(conversation_id: str, db: Session = Depends(get_db), user_id: str = Depends(get_current_user)):
    """Delete a conversation and all its messages."""
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id, Conversation.user_id == user_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
        
    db.delete(conversation)
    db.commit()
    return {"status": "success"}
