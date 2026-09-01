import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from app.exceptions import AppException, NotFoundException
from app.repositories.booking_repository import BookingRepository
from app.repositories.package_repository import PackageRepository
from app.repositories.test_repository import TestRepository


class BookingService:
    def __init__(self) -> None:
        self.repo = BookingRepository()
        self.test_repo = TestRepository()
        self.package_repo = PackageRepository()

    def _new_booking_id(self) -> str:
        return f"bkg_{uuid.uuid4().hex[:16]}"

    async def _resolve_item(self, item_id: str, item_type: str) -> Dict[str, Any]:
        """Look up a test or package in the catalog. Price/name always comes from here —
        never from what the client sent. This mirrors the same 'DB is the source of
        truth' rule used everywhere else in this backend."""
        if item_type == "test":
            doc = await self.test_repo.get_by_id(item_id)
            if not doc:
                raise NotFoundException(f"Test '{item_id}' not found or inactive")
            return {"item_id": doc["id"], "item_type": "test", "name": doc["name"], "price": doc["price"]}

        if item_type == "package":
            doc = await self.package_repo.get_by_id(item_id)
            if not doc:
                raise NotFoundException(f"Package '{item_id}' not found or inactive")
            return {
                "item_id": doc["package_id"], "item_type": "package",
                "name": doc["package_name"], "price": doc["price"],
            }

        raise AppException(f"Invalid item_type '{item_type}'", status_code=422)

    async def create_booking(
        self,
        items: List[Dict[str, str]],
        patient_name: str,
        patient_age: Optional[int],
        patient_gender: Optional[str],
        relation: str,
        user_id: Optional[str],
        session_id: Optional[str],
        home_collection: bool,
        address: Optional[str],
        preferred_date: Optional[str],
        preferred_time_slot: Optional[str],
        notes: Optional[str],
    ) -> Dict[str, Any]:
        if home_collection and not address:
            raise AppException("Address is required when home_collection is true", status_code=422)

        resolved_items: List[Dict[str, Any]] = []
        for item in items:
            resolved = await self._resolve_item(item["item_id"], item["item_type"])
            resolved_items.append(resolved)

        total_amount = round(sum(i["price"] for i in resolved_items), 2)

        now = datetime.now(timezone.utc)
        booking_doc = {
            "booking_id": self._new_booking_id(),
            "user_id": user_id,
            "session_id": session_id,
            "patient_name": patient_name,
            "patient_age": patient_age,
            "patient_gender": patient_gender,
            "relation": relation,
            "items": resolved_items,
            "total_amount": total_amount,
            "home_collection": home_collection,
            "address": address,
            "preferred_date": preferred_date,
            "preferred_time_slot": preferred_time_slot,
            "status": "pending_confirmation",
            "payment_status": "not_applicable_demo",
            "notes": notes,
            "is_demo_booking": True,
            "created_at": now,
            "updated_at": now,
            "cancelled_at": None,
        }
        return await self.repo.create(booking_doc)

    async def get_booking(self, booking_id: str) -> Optional[Dict[str, Any]]:
        return await self.repo.get_by_id(booking_id)

    async def list_for_user(self, user_id: str) -> List[Dict[str, Any]]:
        return await self.repo.get_by_user(user_id)

    async def list_for_session(self, session_id: str) -> List[Dict[str, Any]]:
        return await self.repo.get_by_session(session_id)

    async def cancel_booking(self, booking_id: str) -> Dict[str, Any]:
        booking = await self.repo.get_by_id(booking_id)
        if not booking:
            raise NotFoundException(f"Booking '{booking_id}' not found")
        if booking["status"] in ("completed", "cancelled"):
            raise AppException(
                f"Booking cannot be cancelled — current status is '{booking['status']}'", status_code=409
            )
        now = datetime.now(timezone.utc)
        await self.repo.update_status(booking_id, "cancelled", extra={"cancelled_at": now, "updated_at": now})
        booking["status"] = "cancelled"
        booking["cancelled_at"] = now
        return booking

    async def update_status(self, booking_id: str, status: str) -> Dict[str, Any]:
        booking = await self.repo.get_by_id(booking_id)
        if not booking:
            raise NotFoundException(f"Booking '{booking_id}' not found")
        if booking["status"] == "cancelled":
            raise AppException("Cannot change status of a cancelled booking", status_code=409)
        now = datetime.now(timezone.utc)
        await self.repo.update_status(booking_id, status, extra={"updated_at": now})
        booking["status"] = status
        booking["updated_at"] = now
        return booking


booking_service = BookingService()