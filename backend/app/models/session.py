"""Pydantic models for session management."""

from datetime import datetime
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field


class Address(BaseModel):
    """Customer address model."""
    street: str
    city: str
    state: str
    zip_code: str


class CustomerData(BaseModel):
    """Customer information model."""
    name: Optional[str] = None
    address: Optional[Address] = None


class EnrollmentState(BaseModel):
    """Enrollment state model."""
    language: Optional[str] = None  # 'en' or 'es'
    current_step: int = 1
    customer_data: CustomerData = Field(default_factory=CustomerData)
    validation_result: Optional[Dict[str, Any]] = None
    service_check_result: Optional[Dict[str, Any]] = None
    enrollment_complete: bool = False


class ConversationMessage(BaseModel):
    """Single conversation message."""
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")


class SessionData(BaseModel):
    """Complete session data model."""
    session_id: str
    created_at: str
    expires_at: str
    last_updated: str
    state: EnrollmentState
    conversation_history: List[ConversationMessage] = Field(default_factory=list)


class CreateSessionRequest(BaseModel):
    """Request to create a new session."""
    pass  # No parameters needed, session_id will be generated


class CreateSessionResponse(BaseModel):
    """Response with new session ID."""
    session_id: str
    created_at: str
    expires_at: str


class GetSessionResponse(BaseModel):
    """Response with session data."""
    success: bool
    session_data: Optional[SessionData] = None
    error: Optional[str] = None


class WebSocketMessage(BaseModel):
    """WebSocket message format."""
    content: str
    session_id: Optional[str] = None


class WebSocketResponse(BaseModel):
    """WebSocket response format."""
    type: str  # 'message', 'error', 'status'
    content: str
    current_step: Optional[int] = None
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
