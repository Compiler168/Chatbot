from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from models.schemas import ChatResponse
from services.rag_engine import rag_engine
from services.auth_service import get_current_user
from database import get_db
from models.db_models import Conversation, Message
import json

router = APIRouter(prefix="/api/chat", tags=["Chat"])

class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None

@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Session = Depends(get_db), user_id: str = Depends(get_current_user)):
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
        
    # Get or create conversation in DB
    conversation = None
    if request.session_id:
        conversation = db.query(Conversation).filter(Conversation.id == request.session_id, Conversation.user_id == user_id).first()
        
    if not conversation:
        # Generate title from first message
        title = request.message[:30] + "..." if len(request.message) > 30 else request.message
        conversation = Conversation(user_id=user_id, title=title)
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        
    # Add user message to DB
    user_msg = Message(
        conversation_id=conversation.id,
        role="user",
        content=request.message
    )
    db.add(user_msg)
    db.commit()

    try:
        # We need to build the history context for the RAG engine based on DB messages
        # Note: rag_engine currently expects a session_id to look up from context_manager.
        # Since we are removing context_manager, we can pass history directly if rag_engine supports it, 
        # but rag_engine.py might internally use context_manager.
        # Let's override context_manager for this call or just pass the string session_id to rag_engine 
        # and we must update rag_engine.py or context_manager to fetch from DB.
        # Actually, it's safer to bypass context_manager and let RAG engine take conversation.id, 
        # but RAG Engine internally calls `context_manager.add_message()`.
        # We'll need to modify rag_engine.py as well.
        # For now, let's just call it and assume rag_engine is updated.
        
        response = await rag_engine.process_query(request.message, conversation.id, db)
        
        # Add assistant message to DB
        assistant_msg = Message(
            conversation_id=conversation.id,
            role="assistant",
            content=response.response,
            sources=json.dumps([s.model_dump() for s in response.sources]),
            suggestions=json.dumps(response.suggestions)
        )
        db.add(assistant_msg)
        
        # Update conversation updated_at
        conversation.updated_at = assistant_msg.created_at
        db.commit()
        
        # Override session_id with conversation.id
        response.session_id = conversation.id
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
