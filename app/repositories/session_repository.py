from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from app.db.mongodb import get_database


class SessionRepository:
    """All MongoDB access for `chat_sessions` and `chat_messages` collections."""

    @property
    def sessions(self):
        return get_database().chat_sessions

    @property
    def messages(self):
        return get_database().chat_messages

    async def create_session(self, session_doc: Dict[str, Any]) -> Dict[str, Any]:
        await self.sessions.insert_one(session_doc)
        return session_doc

    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        return await self.sessions.find_one({"session_id": session_id})

    async def update_session_context(
        self, session_id: str, context: Dict[str, Any], detected_intent: Optional[str] = None
    ) -> None:
        update: Dict[str, Any] = {
            "context": context,
            "updated_at": datetime.now(timezone.utc),
        }
        if detected_intent:
            update["detected_intent"] = detected_intent
        await self.sessions.update_one({"session_id": session_id}, {"$set": update})

    async def delete_session(self, session_id: str) -> bool:
        result = await self.sessions.delete_one({"session_id": session_id})
        await self.messages.delete_many({"session_id": session_id})
        return result.deleted_count > 0

    async def add_message(self, message_doc: Dict[str, Any]) -> Dict[str, Any]:
        await self.messages.insert_one(message_doc)
        return message_doc

    async def get_messages(self, session_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        cursor = self.messages.find({"session_id": session_id}).sort("created_at", 1).limit(limit)
        return [doc async for doc in cursor]

    async def get_recent_messages(self, session_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        cursor = self.messages.find({"session_id": session_id}).sort("created_at", -1).limit(limit)
        results = [doc async for doc in cursor]
        results.reverse()
        return results
