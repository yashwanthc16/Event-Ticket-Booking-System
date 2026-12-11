from fastapi import HTTPException, status

from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import AuthResponse, UserLoginRequest, UserRegisterRequest, UserResponse


class AuthService:
    """Handles user registration, credential verification, and token issuance."""

    def __init__(self, user_repo: UserRepository) -> None:
        self._user_repo = user_repo

    def register(self, payload: UserRegisterRequest) -> AuthResponse:
        """Register a standard user account; public registration always assigns 'user' role."""
        if self._user_repo.get_by_email(payload.email) is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email is already registered.",
            )

        user = self._user_repo.create(
            name=payload.name,
            email=payload.email,
            hashed_password=hash_password(payload.password),
            role="user",
        )
        return self._build_auth_response(user)

    def login(self, payload: UserLoginRequest) -> AuthResponse:
        """Verify user credentials and return a signed JWT access token."""
        user = self._user_repo.get_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return self._build_auth_response(user)

    @staticmethod
    def _build_auth_response(user: User) -> AuthResponse:
        token = create_access_token(subject=str(user.id), role=user.role)
        return AuthResponse(
            access_token=token,
            token_type="bearer",
            user=UserResponse.model_validate(user),
        )
