from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.seed import seed_initial_data
from app.models.event import Event
from app.models.user import User


def test_seed_initial_data_is_idempotent(db_session: Session) -> None:
    """Seeding populates default admin and starter events once without duplicating."""
    settings = get_settings()

    seed_initial_data(db_session)
    admin_count = (
        db_session.query(User)
        .filter(User.email == settings.default_admin_email.lower())
        .count()
    )
    event_count = db_session.query(Event).count()

    assert admin_count == 1
    assert event_count == 5

    # Running seed a second time must not duplicate records
    seed_initial_data(db_session)
    assert (
        db_session.query(User)
        .filter(User.email == settings.default_admin_email.lower())
        .count()
        == 1
    )
    assert db_session.query(Event).count() == 5
