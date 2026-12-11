from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, StrictInt

from app.schemas.event import EventResponse


class BookTicketsRequest(BaseModel):
    """Payload for booking one or more whole tickets for an upcoming event."""

    tickets: StrictInt = Field(..., ge=1)


class AddSeatsRequest(BaseModel):
    """Payload for an administrator to add seats to an existing event."""

    seats: StrictInt = Field(..., ge=1)


class BookingResponse(BaseModel):
    """Serialized booking record including snapshot price, status, and event summary."""

    id: int
    user_id: int
    event_id: int
    tickets: int
    total_price: float
    booked_at: datetime
    status: str
    event: EventResponse

    model_config = ConfigDict(from_attributes=True)
