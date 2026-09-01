import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.repositories.session_repository import SessionRepository


class SessionService:
    def __init__(self) -> None:
        self.repo = SessionRepository()

    def _new_session_id(self) -> str:
        return f"sess_{uuid.uuid4().hex[:16]}"

    async def get_or_create_session(
        self, session_id: Optional[str], user_id: Optional[str], language: str = "en"
    ) -> Dict[str, Any]:
        if session_id:
            existing = await self.repo.get_session(session_id)
            if existing:
                return existing

        new_id = session_id or self._new_session_id()
        now = datetime.now(timezone.utc)
        session_doc = {
            "session_id": new_id,
            "user_id": user_id,
            "language": language,
            "context": {},
            "detected_intent": None,
            "created_at": now,
            "updated_at": now,
        }
        return await self.repo.create_session(session_doc)

    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        return await self.repo.get_session(session_id)

    async def delete_session(self, session_id: str) -> bool:
        return await self.repo.delete_session(session_id)

    async def append_message(
        self, session_id: str, role: str, content: str, intent: Optional[str] = None, language: str = "en"
    ) -> None:
        await self.repo.add_message(
            {
                "session_id": session_id,
                "role": role,
                "content": content,
                "intent": intent,
                "language": language,
                "created_at": datetime.now(timezone.utc),
            }
        )

    async def get_messages(self, session_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        return await self.repo.get_messages(session_id, limit=limit)

    async def get_recent_history_text(self, session_id: str) -> str:
        messages = await self.repo.get_recent_messages(
            session_id, limit=settings.MAX_CONVERSATION_HISTORY
        )
        lines = [f"{m['role']}: {m['content']}" for m in messages]
        return "\n".join(lines)

    async def update_context(
        self, session_id: str, context: Dict[str, Any], detected_intent: Optional[str] = None
    ) -> None:
        await self.repo.update_session_context(session_id, context, detected_intent)


session_service = SessionService()
