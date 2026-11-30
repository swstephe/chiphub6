"""Schemas of the event service."""

from datetime import datetime
from enum import StrEnum

from pydantic import Field

from shared.schemas.base import Contract
from shared.schemas.contact import ContactSchema


class EventStatus(StrEnum):
    """An attendee's reply to an event."""

    ACCEPTED = "accepted"
    DECLINED = "declined"
    TENTATIVE = "tentative"


class EventSchema(Contract):
    """A stored event with its attendees."""

    id: int
    title: str
    description: str | None = None
    start: datetime
    end: datetime
    attendees: list[ContactSchema] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class EventCreateSchema(Contract):
    """The fields needed to create an event. Attendees are contact emails."""

    title: str
    description: str | None = None
    start: datetime
    end: datetime
    attendees: list[str] = Field(default_factory=list)


class EventRespondSchema(Contract):
    """An attendee, given by email or name, and their reply."""

    attendee: str
    status: EventStatus


class EventSearchSchema(Contract):
    """List filter: text in the title or description, start before/after, attendee email or name."""

    title: str | None = None
    description: str | None = None
    before: datetime | None = None
    after: datetime | None = None
    attendee: str | None = None


class EventUpdateSchema(Contract):
    """New values for an event. Attendees are contact emails."""

    title: str
    description: str | None = None
    start: datetime
    end: datetime
    attendees: list[str] = Field(default_factory=list)
