from datetime import timedelta

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.datetime_utils import utc_now
from app.core.security import hash_password
from app.models.event import Event
from app.models.user import User


def seed_initial_data(db: Session) -> None:
    """Populate a default admin account and starter upcoming events if absent."""
    settings = get_settings()

    admin = db.query(User).filter(User.email == settings.default_admin_email.lower()).first()
    if admin is None:
        admin = User(
            name=settings.default_admin_name,
            email=settings.default_admin_email.lower(),
            hashed_password=hash_password(settings.default_admin_password),
            role="admin",
        )
        db.add(admin)

    if db.query(Event).count() == 0:
        now = utc_now()
        starter_events = [
            Event(
                event_code="CON-2026-NYE",
                name="Midnight Symphony & Laser Gala",
                venue="Royal Civic Amphitheatre",
                category="concert",
                date_time=now + timedelta(days=5, hours=3),
                ticket_price=85.00,
                seats_available=120,
            ),
            Event(
                event_code="CONF-2026-AI",
                name="Global AI & Cloud Architecture Summit",
                venue="Metro Convention Center, Hall A",
                category="conference",
                date_time=now + timedelta(days=12),
                ticket_price=199.00,
                seats_available=250,
            ),
            Event(
                event_code="SPT-2026-FIN",
                name="Premier City Cup Finals",
                venue="National Olympic Stadium",
                category="sports",
                date_time=now + timedelta(days=18, hours=2),
                ticket_price=65.00,
                seats_available=45,
            ),
            Event(
                event_code="THT-2026-HAM",
                name="The Glass Orchestra: Stage Revival",
                venue="Grand Opera Playhouse",
                category="theatre",
                date_time=now + timedelta(days=24, hours=4),
                ticket_price=110.00,
                seats_available=8,
            ),
            Event(
                event_code="CON-2026-IND",
                name="Indie Acoustic Twilight Sessions",
                venue="Harborfront Pavilion",
                category="concert",
                date_time=now + timedelta(days=30),
                ticket_price=42.50,
                seats_available=0,
            ),
        ]
        db.add_all(starter_events)

    db.commit()
