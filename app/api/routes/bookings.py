from fastapi import APIRouter, Query

from app.exceptions import NotFoundException
from app.schemas.booking import (
    BookingCreateResponse,
    BookingListResponse,
    BookingOut,
    CreateBookingRequest,
    UpdateBookingStatusRequest,
)
from app.services.booking_service import booking_service

router = APIRouter(prefix="/api/v1/bookings", tags=["Bookings"])


def _to_out(doc: dict) -> BookingOut:
    return BookingOut(**doc)


@router.post("", response_model=BookingCreateResponse)
async def create_booking(request: CreateBookingRequest) -> BookingCreateResponse:
    booking = await booking_service.create_booking(
        items=[i.model_dump() for i in request.items],
        patient_name=request.patient_name,
        patient_age=request.patient_age,
        patient_gender=request.patient_gender,
        relation=request.relation,
        user_id=request.user_id,
        session_id=request.session_id,
        home_collection=request.home_collection,
        address=request.address,
        preferred_date=request.preferred_date,
        preferred_time_slot=request.preferred_time_slot,
        notes=request.notes,
    )
    return BookingCreateResponse(booking=_to_out(booking))


@router.get("/{booking_id}", response_model=BookingOut)
async def get_booking(booking_id: str) -> BookingOut:
    booking = await booking_service.get_booking(booking_id)
    if not booking:
        raise NotFoundException(f"Booking '{booking_id}' not found")
    return _to_out(booking)


@router.get("", response_model=BookingListResponse)
async def list_bookings(
    user_id: str | None = Query(default=None),
    session_id: str | None = Query(default=None),
) -> BookingListResponse:
    if not user_id and not session_id:
        raise NotFoundException("Provide either user_id or session_id to list bookings")
    if user_id:
        bookings = await booking_service.list_for_user(user_id)
    else:
        bookings = await booking_service.list_for_session(session_id)  # type: ignore[arg-type]
    return BookingListResponse(count=len(bookings), bookings=[_to_out(b) for b in bookings])


@router.patch("/{booking_id}/cancel", response_model=BookingOut)
async def cancel_booking(booking_id: str) -> BookingOut:
    booking = await booking_service.cancel_booking(booking_id)
    return _to_out(booking)


@router.patch("/{booking_id}/status", response_model=BookingOut)
async def update_booking_status(booking_id: str, request: UpdateBookingStatusRequest) -> BookingOut:
    """Simulates lab-staff-side status progression (confirmed -> sample_collected -> report_ready -> completed).
    Not exposed to end users in a real deployment — would sit behind staff auth."""
    booking = await booking_service.update_status(booking_id, request.status)
    return _to_out(booking)