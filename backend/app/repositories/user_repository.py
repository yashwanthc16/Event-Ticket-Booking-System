from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    """Encapsulates persistence queries for User entities."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_by_id(self, user_id: int) -> User | None:
        return self._db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        return self._db.query(User).filter(User.email == email.lower()).first()

    def create(self, name: str, email: str, hashed_password: str, role: str = "user") -> User:
        user = User(
            name=name,
            email=email.lower(),
            hashed_password=hashed_password,
            role=role,
        )
        self._db.add(user)
        self._db.commit()
        self._db.refresh(user)
        return user
