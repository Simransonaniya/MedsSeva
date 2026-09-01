from datetime import datetime, timezone
from typing import List, Optional

from pydantic import BaseModel, Field


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class BookingItem(BaseModel):
    item_id: str
    item_type: str  # "test" | "package"
    name: str
    price: float  # always set server-side from the catalog, never trusted from client


class BookingModel(BaseModel):
    booking_id: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None

    patient_name: str
    patient_age: Optional[int] = None
    patient_gender: Optional[str] = None
    relation: str = "self"  # "self" | "father" | "mother" | "spouse" | "child" | "other"

    items: List[BookingItem]
    total_amount: float

    home_collection: bool = False
    address: Optional[str] = None
    preferred_date: Optional[str] = None  # "YYYY-MM-DD"
    preferred_time_slot: Optional[str] = None  # e.g. "8:00 AM - 10:00 AM"

    status: str = "pending_confirmation"
    payment_status: str = "not_applicable_demo"
    notes: Optional[str] = None

    is_demo_booking: bool = True

    created_at: datetime = Field(default_factory=utcnow)
    updated_at: datetime = Field(default_factory=utcnow)
    cancelled_at: Optional[datetime] = None