from datetime import datetime

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_admin
from app.core.database import get_db
from app.models.user import User
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.schemas.booking import AddSeatsRequest, BookingResponse, BookTicketsRequest
from app.schemas.event import EventCreateRequest, EventResponse, EventUpdateRequest
from app.services.booking_service import BookingService
from app.services.event_service import EventService

router = APIRouter(prefix="/api/events", tags=["Events"])


def get_event_service(db: Session = Depends(get_db)) -> EventService:
    """Dependency factory providing EventService with EventRepository."""
    return EventService(EventRepository(db))


def get_booking_service(db: Session = Depends(get_db)) -> BookingService:
    """Dependency factory providing BookingService with its repositories."""
    return BookingService(BookingRepository(db), EventRepository(db))


@router.get("", response_model=list[EventResponse], status_code=status.HTTP_200_OK)
def list_upcoming_events(
    _current_user: User = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service),
) -> list[EventResponse]:
    """Return all upcoming events ordered chronologically."""
    return event_service.list_upcoming_events()


@router.get("/search", response_model=list[EventResponse], status_code=status.HTTP_200_OK)
def search_events(
    name: str | None = Query(default=None),
    venue: str | None = Query(default=None),
    category: str | None = Query(default=None),
    start_date: datetime | None = Query(default=None),
    end_date: datetime | None = Query(default=None),
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    include_past: bool = Query(default=False),
    _current_user: User = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service),
) -> list[EventResponse]:
    """Search events by name, venue, category, date range, or price range."""
    return event_service.search_events(
        name=name,
        venue=venue,
        category=category,
        start_date=start_date,
        end_date=end_date,
        min_price=min_price,
        max_price=max_price,
        include_past=include_past,
    )


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    payload: EventCreateRequest,
    _admin: User = Depends(require_admin),
    event_service: EventService = Depends(get_event_service),
) -> EventResponse:
    """Create a new event (Admin only)."""
    return event_service.create_event(payload)


@router.put("/{event_id}", response_model=EventResponse, status_code=status.HTTP_200_OK)
def update_event(
    event_id: int,
    payload: EventUpdateRequest,
    _admin: User = Depends(require_admin),
    event_service: EventService = Depends(get_event_service),
) -> EventResponse:
    """Update an existing event's details (Admin only)."""
    return event_service.update_event(event_id, payload)


@router.delete("/{event_id}", status_code=status.HTTP_200_OK)
def delete_event(
    event_id: int,
    _admin: User = Depends(require_admin),
    event_service: EventService = Depends(get_event_service),
) -> dict[str, str]:
    """Delete an existing event (Admin only)."""
    return event_service.delete_event(event_id)


@router.post(
    "/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def book_event_tickets(
    event_id: int,
    payload: BookTicketsRequest,
    current_user: User = Depends(get_current_user),
    booking_service: BookingService = Depends(get_booking_service),
) -> BookingResponse:
    """Book one or more whole tickets for an upcoming event."""
    return booking_service.book_tickets(current_user, event_id, payload)


@router.post(
    "/{event_id}/add-seats",
    response_model=EventResponse,
    status_code=status.HTTP_200_OK,
)
def add_event_seats(
    event_id: int,
    payload: AddSeatsRequest,
    _admin: User = Depends(require_admin),
    booking_service: BookingService = Depends(get_booking_service),
) -> EventResponse:
    """Add seats to an existing event (Admin only)."""
    return booking_service.add_seats(event_id, payload)
