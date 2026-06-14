from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.db_models import Conversation, SharedChat
from services.auth_service import get_current_user
from pydantic import BaseModel
from .conversations import ChatDetail, MessageItem
import json

router = APIRouter(prefix="/api/share", tags=["Share"])

class ShareResponse(BaseModel):
    share_id: str
    url: str

@router.post("/{conversation_id}", response_model=ShareResponse)
def share_conversation(conversation_id: str, db: Session = Depends(get_db), user_id: str = Depends(get_current_user)):
    """Generate a share link for a conversation."""
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id, Conversation.user_id == user_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
        
    # Check if already shared
    existing_share = db.query(SharedChat).filter(SharedChat.conversation_id == conversation_id).first()
    if existing_share:
        return {"share_id": existing_share.share_id, "url": f"/shared.html?id={existing_share.share_id}"}
        
    # Create new share
    shared_chat = SharedChat(conversation_id=conversation.id)
    db.add(shared_chat)
    db.commit()
    db.refresh(shared_chat)
    
    return {"share_id": shared_chat.share_id, "url": f"/shared.html?id={shared_chat.share_id}"}

@router.get("/{share_id}", response_model=ChatDetail)
def get_shared_conversation(share_id: str, db: Session = Depends(get_db)):
    """Retrieve a shared conversation by its share_id (No Auth Required)."""
    shared_chat = db.query(SharedChat).filter(SharedChat.share_id == share_id).first()
    if not shared_chat:
        raise HTTPException(status_code=404, detail="Shared chat not found")
        
    conversation = shared_chat.conversation
    
    messages_out = []
    for msg in conversation.messages:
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
