from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables or defaults."""

    app_name: str = "Event Ticket Booking System"
    database_url: str = "sqlite:///./ticket_booking.db"
    jwt_secret_key: str = "dev-secret-key-change-in-production-min-32-bytes"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]
    default_admin_name: str = "System Admin"
    default_admin_email: str = "admin@ticketflow.dev"
    default_admin_password: str = "Admin@12345"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
