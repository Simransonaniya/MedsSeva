from typing import Any, Dict, Optional

from fastapi import APIRouter
from pydantic import BaseModel

from app.db.mongodb import get_database
from app.exceptions import NotFoundException
from app.schemas.chat import FeedbackRequest
from app.services.session_service import session_service

router = APIRouter(prefix="/api/v1", tags=["Sessions"])


class CreateSessionRequest(BaseModel):
    user_id: Optional[str] = None
    language: str = "en"


@router.post("/sessions")
async def create_session(request: CreateSessionRequest) -> Dict[str, Any]:
    session = await session_service.get_or_create_session(
        session_id=None, user_id=request.user_id, language=request.language
    )
    return {"success": True, "session_id": session["session_id"]}


@router.get("/sessions/{session_id}")
async def get_session(session_id: str) -> Dict[str, Any]:
    session = await session_service.get_session(session_id)
    if not session:
        raise NotFoundException(f"Session '{session_id}' not found")
    session.pop("_id", None)
    return {"success": True, "session": session}


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str) -> Dict[str, Any]:
    deleted = await session_service.delete_session(session_id)
    if not deleted:
        raise NotFoundException(f"Session '{session_id}' not found")
    return {"success": True, "deleted": True}


@router.get("/sessions/{session_id}/messages")
async def get_session_messages(session_id: str) -> Dict[str, Any]:
    messages = await session_service.get_messages(session_id)
    for m in messages:
        m.pop("_id", None)
    return {"success": True, "count": len(messages), "messages": messages}


@router.post("/feedback")
async def submit_feedback(request: FeedbackRequest) -> Dict[str, Any]:
    db = get_database()
    await db.feedback.insert_one(request.model_dump())
    return {"success": True, "message": "Thank you for your feedback!"}
