from datetime import datetime
from enum import Enum

from pydantic import Field

from chiphub_shared.schemas.base import Contract
from chiphub_shared.schemas.contact import ContactSchema


class EventStatus(str, Enum):
    ACCEPTED = "accepted"
    DECLINED = "declined"
    TENTATIVE = "tentative"


class EventSchema(Contract):
    id: int
    title: str
    description: str | None = None
    start: datetime
    end: datetime
    attendees: list[ContactSchema] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class EventCreateSchema(Contract):
    title: str
    description: str | None = None
    start: datetime
    end: datetime
    attendees: list[str] = Field(default_factory=list)


class EventRespondSchema(Contract):
    attendee: str
    status: EventStatus


class EventSearchSchema(Contract):
    title: str | None = None
    description: str | None = None
    before: datetime | None = None
    after: datetime | None = None
    attendee: str | None = None


class EventUpdateSchema(Contract):
    title: str
    description: str | None = None
    start: datetime
    end: datetime
    attendees: list[str] = Field(default_factory=list)
