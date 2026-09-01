from typing import Any, Dict, List, Optional

from app.db.mongodb import get_database


class BookingRepository:
    @property
    def collection(self):
        return get_database().bookings

    async def create(self, booking_doc: Dict[str, Any]) -> Dict[str, Any]:
        await self.collection.insert_one(booking_doc)
        return booking_doc

    async def get_by_id(self, booking_id: str) -> Optional[Dict[str, Any]]:
        return await self.collection.find_one({"booking_id": booking_id})

    async def get_by_user(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        cursor = self.collection.find({"user_id": user_id}).sort("created_at", -1).limit(limit)
        return [doc async for doc in cursor]

    async def get_by_session(self, session_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        cursor = self.collection.find({"session_id": session_id}).sort("created_at", -1).limit(limit)
        return [doc async for doc in cursor]

    async def update_status(self, booking_id: str, status: str, extra: Optional[Dict[str, Any]] = None) -> bool:
        update: Dict[str, Any] = {"status": status}
        if extra:
            update.update(extra)
        result = await self.collection.update_one({"booking_id": booking_id}, {"$set": update})
        return result.modified_count > 0