import logging

from fastapi import APIRouter

from app.core.security import sanitize_text, validate_message_length
from app.exceptions import AppException
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import chat_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["Chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    cleaned = sanitize_text(request.message)
    if not validate_message_length(cleaned):
        raise AppException("Message must be between 1 and the configured max length.", status_code=422)

    result = await chat_service.handle_message(
        message=cleaned,
        session_id=request.session_id,
        user_id=request.user_id,
        language_pref=request.language,
    )
    return ChatResponse(**result)
