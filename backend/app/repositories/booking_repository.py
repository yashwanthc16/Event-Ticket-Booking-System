from sqlalchemy.orm import Session, joinedload

from app.models.booking import Booking


class BookingRepository:
    """Encapsulates persistence queries for Booking entities."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_by_id(self, booking_id: int) -> Booking | None:
        return (
            self._db.query(Booking)
            .options(joinedload(Booking.event))
            .filter(Booking.id == booking_id)
            .first()
        )

    def list_by_user(self, user_id: int) -> list[Booking]:
        return (
            self._db.query(Booking)
            .options(joinedload(Booking.event))
            .filter(Booking.user_id == user_id)
            .order_by(Booking.booked_at.desc(), Booking.id.desc())
            .all()
        )

    def add(self, booking: Booking) -> None:
        self._db.add(booking)

    def commit_and_refresh(self, instance) -> None:
        self._db.commit()
        self._db.refresh(instance)
