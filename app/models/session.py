from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ChatMessageModel(BaseModel):
    session_id: str
    role: str  # "user" | "assistant"
    content: str
    intent: Optional[str] = None
    language: Optional[str] = "en"
    created_at: datetime = Field(default_factory=utcnow)


class SessionModel(BaseModel):
    session_id: str
    user_id: Optional[str] = None
    language: str = "en"
    context: Dict[str, Any] = Field(default_factory=dict)
    detected_intent: Optional[str] = None
    created_at: datetime = Field(default_factory=utcnow)
    updated_at: datetime = Field(default_factory=utcnow)
