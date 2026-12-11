from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.datetime_utils import ensure_utc, utc_now
from app.models.event import Event


class EventRepository:
    """Encapsulates persistence and query operations for Event entities."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_by_id(self, event_id: int) -> Event | None:
        return self._db.get(Event, event_id)

    def get_by_code(self, event_code: str) -> Event | None:
        return (
            self._db.query(Event)
            .filter(func.upper(Event.event_code) == event_code.strip().upper())
            .first()
        )

    def list_upcoming(self, reference_time: datetime | None = None) -> list[Event]:
        now = ensure_utc(reference_time) if reference_time else utc_now()
        return (
            self._db.query(Event)
            .filter(Event.date_time > now)
            .order_by(Event.date_time.asc())
            .all()
        )

    def search(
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
        reference_time: datetime | None = None,
    ) -> list[Event]:
        query = self._db.query(Event)
        if not include_past:
            now = ensure_utc(reference_time) if reference_time else utc_now()
            query = query.filter(Event.date_time > now)

        if name:
            query = query.filter(Event.name.ilike(f"%{name.strip()}%"))
        if venue:
            query = query.filter(Event.venue.ilike(f"%{venue.strip()}%"))
        if category:
            query = query.filter(func.lower(Event.category) == category.strip().lower())
        if start_date is not None:
            query = query.filter(Event.date_time >= ensure_utc(start_date))
        if end_date is not None:
            query = query.filter(Event.date_time <= ensure_utc(end_date))
        if min_price is not None:
            query = query.filter(Event.ticket_price >= min_price)
        if max_price is not None:
            query = query.filter(Event.ticket_price <= max_price)

        return query.order_by(Event.date_time.asc()).all()

    def create(self, event: Event) -> Event:
        self._db.add(event)
        self._db.commit()
        self._db.refresh(event)
        return event

    def save(self, event: Event) -> Event:
        self._db.add(event)
        self._db.commit()
        self._db.refresh(event)
        return event

    def delete(self, event: Event) -> None:
        self._db.delete(event)
        self._db.commit()

    def decrement_seats_if_available(self, event_id: int, tickets: int) -> bool:
        """Atomically decrement seats only when enough seats remain."""
        updated = (
            self._db.query(Event)
            .filter(Event.id == event_id, Event.seats_available >= tickets)
            .update(
                {Event.seats_available: Event.seats_available - tickets},
                synchronize_session=False,
            )
        )
        return updated == 1

    def increment_seats(self, event_id: int, seats: int) -> None:
        """Atomically increment available seats on an event."""
        self._db.query(Event).filter(Event.id == event_id).update(
            {Event.seats_available: Event.seats_available + seats},
            synchronize_session=False,
        )
