from contextlib import nullcontext
from pathlib import Path
from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.core.database import Base, get_db
from app.core.security import create_access_token, hash_password
from app.main import app
from app.models.user import User


@pytest.fixture()
def db_session(tmp_path: Path) -> Generator[Session, None, None]:
    """Provide an isolated file-backed SQLite database session per test."""
    db_file = tmp_path / "test_ticket_booking.db"
    engine = create_engine(
        f"sqlite:///{db_file}",
        connect_args={"check_same_thread": False},
    )

    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture()
def client(db_session: Session, monkeypatch: pytest.MonkeyPatch) -> Generator[TestClient, None, None]:
    """Provide a FastAPI TestClient wired to the isolated test SQLite DB."""

    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    monkeypatch.setattr("app.main.init_db", lambda: None)
    monkeypatch.setattr("app.main.seed_initial_data", lambda _db: None)
    monkeypatch.setattr("app.main.SessionLocal", lambda: nullcontext(db_session))
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def regular_user(db_session: Session) -> User:
    """Create and persist a standard user in the test database."""
    user = User(
        name="Alice Walker",
        email="alice@example.com",
        hashed_password=hash_password("Password123!"),
        role="user",
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture()
def admin_user(db_session: Session) -> User:
    """Create and persist an admin user in the test database."""
    user = User(
        name="Admin User",
        email="admin@example.com",
        hashed_password=hash_password("AdminPass123!"),
        role="admin",
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture()
def user_headers(regular_user: User) -> dict[str, str]:
    """Return Bearer authorization headers for a regular user."""
    token = create_access_token(subject=str(regular_user.id), role=regular_user.role)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def admin_headers(admin_user: User) -> dict[str, str]:
    """Return Bearer authorization headers for an admin user."""
    token = create_access_token(subject=str(admin_user.id), role=admin_user.role)
    return {"Authorization": f"Bearer {token}"}
