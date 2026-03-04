"""Dribble AI - Chat Router (Ollama-powered)."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models import ChatHistory, User
from app.schemas import ChatMessage, ChatResponse, ChatHistoryResponse
from app.auth import get_current_user

router = APIRouter(prefix="/api/chat", tags=["Chatbot"])


@router.post("/message", response_model=ChatResponse)
async def send_message(data: ChatMessage, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Send a message to the AI chatbot."""
    from app.agents.chatbot_agent import ChatbotAgent
    agent = ChatbotAgent(db)
    result = await agent.process_message(data.user_id, data.message)
    return result


@router.get("/history/{user_id}", response_model=list[ChatHistoryResponse])
def get_chat_history(user_id: int, limit: int = 50, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get chat history for a student."""
    return db.query(ChatHistory).filter(
        ChatHistory.user_id == user_id,
    ).order_by(desc(ChatHistory.created_at)).limit(limit).all()


@router.delete("/history/{user_id}")
def clear_chat_history(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Clear all chat history for a student."""
    db.query(ChatHistory).filter(ChatHistory.user_id == user_id).delete()
    db.commit()
    return {"message": "Chat history cleared"}
