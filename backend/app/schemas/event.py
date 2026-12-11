from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _clean_non_empty(value: str, field_label: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_label} must not be blank.")
    return cleaned


class EventCreateRequest(BaseModel):
    """Payload to create a new event (Admin only)."""

    event_code: str = Field(..., min_length=1, max_length=64)
    name: str = Field(..., min_length=1, max_length=200)
    venue: str = Field(..., min_length=1, max_length=200)
    category: str = Field(..., min_length=1, max_length=80)
    date_time: datetime
    ticket_price: float = Field(..., ge=0)
    seats_available: int = Field(..., ge=0)

    @field_validator("event_code")
    @classmethod
    def normalize_event_code(cls, value: str) -> str:
        return _clean_non_empty(value, "Event code").upper()

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        return _clean_non_empty(value, "Event name")

    @field_validator("venue")
    @classmethod
    def clean_venue(cls, value: str) -> str:
        return _clean_non_empty(value, "Venue")

    @field_validator("category")
    @classmethod
    def normalize_category(cls, value: str) -> str:
        return _clean_non_empty(value, "Category").lower()


class EventUpdateRequest(BaseModel):
    """Payload to update an existing event's details (Admin only)."""

    event_code: str | None = Field(default=None, min_length=1, max_length=64)
    name: str | None = Field(default=None, min_length=1, max_length=200)
    venue: str | None = Field(default=None, min_length=1, max_length=200)
    category: str | None = Field(default=None, min_length=1, max_length=80)
    date_time: datetime | None = None
    ticket_price: float | None = Field(default=None, ge=0)
    seats_available: int | None = Field(default=None, ge=0)

    @field_validator("event_code")
    @classmethod
    def normalize_event_code(cls, value: str | None) -> str | None:
        return _clean_non_empty(value, "Event code").upper() if value is not None else None

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str | None) -> str | None:
        return _clean_non_empty(value, "Event name") if value is not None else None

    @field_validator("venue")
    @classmethod
    def clean_venue(cls, value: str | None) -> str | None:
        return _clean_non_empty(value, "Venue") if value is not None else None

    @field_validator("category")
    @classmethod
    def normalize_category(cls, value: str | None) -> str | None:
        return _clean_non_empty(value, "Category").lower() if value is not None else None


class EventResponse(BaseModel):
    """Serialized representation of an event."""

    id: int
    event_code: str
    name: str
    venue: str
    category: str
    date_time: datetime
    ticket_price: float
    seats_available: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
