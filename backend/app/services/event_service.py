from datetime import datetime

from fastapi import HTTPException, status

from app.core.datetime_utils import ensure_utc
from app.models.event import Event
from app.repositories.event_repository import EventRepository
from app.schemas.event import EventCreateRequest, EventResponse, EventUpdateRequest


class EventService:
    """Enforces business rules for event creation, lookup, update, and deletion."""

    def __init__(self, event_repo: EventRepository) -> None:
        self._event_repo = event_repo

    def create_event(self, payload: EventCreateRequest) -> EventResponse:
        if self._event_repo.get_by_code(payload.event_code) is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Event code '{payload.event_code}' already exists.",
            )

        event = Event(
            event_code=payload.event_code,
            name=payload.name,
            venue=payload.venue,
            category=payload.category,
            date_time=ensure_utc(payload.date_time),
            ticket_price=round(payload.ticket_price, 2),
            seats_available=payload.seats_available,
        )
        created = self._event_repo.create(event)
        return EventResponse.model_validate(created)

    def list_upcoming_events(self) -> list[EventResponse]:
        events = self._event_repo.list_upcoming()
        return [EventResponse.model_validate(item) for item in events]

    def search_events(
        self,
        *,
        name: str | None = None,
        venue: str | None = None,
        category: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        include_past: bool = False,
    ) -> list[EventResponse]:
        events = self._event_repo.search(
            name=name,
            venue=venue,
            category=category,
            start_date=start_date,
            end_date=end_date,
            min_price=min_price,
            max_price=max_price,
            include_past=include_past,
        )
        return [EventResponse.model_validate(item) for item in events]

    def update_event(self, event_id: int, payload: EventUpdateRequest) -> EventResponse:
        event = self._get_event_or_404(event_id)
        updates = payload.model_dump(exclude_unset=True)

        if "event_code" in updates and updates["event_code"] is not None:
            existing = self._event_repo.get_by_code(updates["event_code"])
            if existing is not None and existing.id != event.id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Event code '{updates['event_code']}' already exists.",
                )

        if "date_time" in updates and updates["date_time"] is not None:
            updates["date_time"] = ensure_utc(updates["date_time"])
        if "ticket_price" in updates and updates["ticket_price"] is not None:
            updates["ticket_price"] = round(updates["ticket_price"], 2)

        for field, value in updates.items():
            setattr(event, field, value)

        saved = self._event_repo.save(event)
        return EventResponse.model_validate(saved)

    def delete_event(self, event_id: int) -> dict[str, str]:
        event = self._get_event_or_404(event_id)
        self._event_repo.delete(event)
        return {"message": "Event deleted successfully."}

    def _get_event_or_404(self, event_id: int) -> Event:
        event = self._event_repo.get_by_id(event_id)
        if event is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Event with id {event_id} was not found.",
            )
        return event
