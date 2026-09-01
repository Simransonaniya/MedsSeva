from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator

VALID_STATUSES = [
    "pending_confirmation",
    "confirmed",
    "sample_collected",
    "report_ready",
    "completed",
    "cancelled",
]

VALID_RELATIONS = ["self", "father", "mother", "spouse", "child", "sibling", "other"]


class BookingItemRequest(BaseModel):
    item_id: str
    item_type: str  # "test" | "package"

    @field_validator("item_type")
    @classmethod
    def validate_item_type(cls, v: str) -> str:
        if v not in ("test", "package"):
            raise ValueError("item_type must be 'test' or 'package'")
        return v


class CreateBookingRequest(BaseModel):
    items: List[BookingItemRequest] = Field(min_length=1)
    patient_name: str = Field(min_length=1, max_length=100)
    patient_age: Optional[int] = Field(default=None, ge=0, le=130)
    patient_gender: Optional[str] = None
    relation: str = "self"
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    home_collection: bool = False
    address: Optional[str] = None
    preferred_date: Optional[str] = None
    preferred_time_slot: Optional[str] = None
    notes: Optional[str] = None

    @field_validator("relation")
    @classmethod
    def validate_relation(cls, v: str) -> str:
        if v not in VALID_RELATIONS:
            raise ValueError(f"relation must be one of {VALID_RELATIONS}")
        return v


class BookingItemOut(BaseModel):
    item_id: str
    item_type: str
    name: str
    price: float


class BookingOut(BaseModel):
    booking_id: str
    user_id: Optional[str] = None
    patient_name: str
    patient_age: Optional[int] = None
    patient_gender: Optional[str] = None
    relation: str
    items: List[BookingItemOut]
    total_amount: float
    home_collection: bool
    address: Optional[str] = None
    preferred_date: Optional[str] = None
    preferred_time_slot: Optional[str] = None
    status: str
    payment_status: str
    notes: Optional[str] = None
    is_demo_booking: bool
    created_at: datetime
    updated_at: datetime
    cancelled_at: Optional[datetime] = None


class BookingCreateResponse(BaseModel):
    success: bool = True
    booking: BookingOut
    message: str = "Booking created successfully."


class BookingListResponse(BaseModel):
    success: bool = True
    count: int
    bookings: List[BookingOut]


class UpdateBookingStatusRequest(BaseModel):
    status: str

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        if v not in VALID_STATUSES:
            raise ValueError(f"status must be one of {VALID_STATUSES}")
        return v