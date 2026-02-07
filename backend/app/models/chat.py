from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class QueryRequest(BaseModel):
    """Single query request"""
    question: str
    document_ids: Optional[list[str]] = None
    top_k: int = Field(default=5, ge=1, le=20)


class ChatMessage(BaseModel):
    """Chat message"""
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    sources: Optional[list[dict]] = None


class ChatRequest(BaseModel):
    """Chat request"""
    session_id: Optional[str] = None
    message: str
    document_ids: Optional[list[str]] = None
    top_k: int = Field(default=5, ge=1, le=20)


class QueryResponse(BaseModel):
    """Query response"""
    answer: str
    sources: list[dict]
    chunks_used: int


class ChatResponse(BaseModel):
    """Chat response"""
    session_id: str
    answer: str
    sources: list[dict]
    chunks_used: int
    timestamp: datetime = Field(default_factory=datetime.now)


class ChatHistory(BaseModel):
    """Chat session history"""
    session_id: str
    messages: list[ChatMessage]
    created_at: datetime
    last_activity: datetime
