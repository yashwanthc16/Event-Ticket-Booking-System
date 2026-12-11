from fastapi import HTTPException, status

from app.core.datetime_utils import ensure_utc, utc_now
from app.models.booking import Booking
from app.models.user import User
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.schemas.booking import AddSeatsRequest, BookingResponse, BookTicketsRequest
from app.schemas.event import EventResponse


class BookingService:
    """Enforces ticket booking, seat replenishment, and cancellation rules."""

    def __init__(
        self, booking_repo: BookingRepository, event_repo: EventRepository
    ) -> None:
        self._booking_repo = booking_repo
        self._event_repo = event_repo

    def book_tickets(
        self, user: User, event_id: int, payload: BookTicketsRequest
    ) -> BookingResponse:
        event = self._get_event_or_404(event_id)
        if ensure_utc(event.date_time) <= utc_now():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot book tickets for a past or already started event.",
            )

        if not self._event_repo.decrement_seats_if_available(event.id, payload.tickets):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Not enough seats available. Remaining seats: {event.seats_available}.",
            )

        booking = Booking(
            user_id=user.id,
            event_id=event.id,
            tickets=payload.tickets,
            total_price=round(event.ticket_price * payload.tickets, 2),
            booked_at=utc_now(),
            status="confirmed",
        )
        self._booking_repo.add(booking)
        self._booking_repo.commit_and_refresh(booking)
        return BookingResponse.model_validate(booking)

    def add_seats(self, event_id: int, payload: AddSeatsRequest) -> EventResponse:
        event = self._get_event_or_404(event_id)
        self._event_repo.increment_seats(event.id, payload.seats)
        self._booking_repo.commit_and_refresh(event)
        return EventResponse.model_validate(event)

    def list_user_bookings(self, user: User) -> list[BookingResponse]:
        bookings = self._booking_repo.list_by_user(user.id)
        return [BookingResponse.model_validate(item) for item in bookings]

    def cancel_booking(self, user: User, booking_id: int) -> BookingResponse:
        booking = self._booking_repo.get_by_id(booking_id)
        if booking is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Booking with id {booking_id} was not found.",
            )

        if booking.user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only cancel your own bookings.",
            )

        if booking.status == "cancelled":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Booking is already cancelled.",
            )

        if ensure_utc(booking.event.date_time) <= utc_now():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot cancel a booking after the event has started.",
            )

        booking.status = "cancelled"
        self._event_repo.increment_seats(booking.event_id, booking.tickets)
        self._booking_repo.commit_and_refresh(booking)
        self._booking_repo.commit_and_refresh(booking.event)
        return BookingResponse.model_validate(booking)

    def _get_event_or_404(self, event_id: int):
        event = self._event_repo.get_by_id(event_id)
        if event is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Event with id {event_id} was not found.",
            )
        return event
