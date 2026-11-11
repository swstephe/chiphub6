from datetime import datetime
from enum import Enum

from pydantic import Field

from chiphub_shared.schemas.base import Contract
from chiphub_shared.schemas.contact import ContactSchema


class EventStatus(str, Enum):
    ACCEPTED = "accepted"
    DECLINED = "declined"
    TENTATIVE = "tentative"


class EventReminderSchema(Contract):
    minutes_before: int | None = None


class EventSchema(Contract):
    id: int
    title: str
    start: datetime
    end: datetime
    all_day: bool
    timezone: str | None
    location: str | None
    description: str | None
    attendees: list[ContactSchema] = Field(default_factory=list)
    recurrence: str | None
    reminders: list[EventReminderSchema] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    version: int


class EventCreateSchema(Contract):
    title: str
    start: datetime
    end: datetime
    all_day: bool
    timezone: str | None
    location: str | None
    description: str | None
    attendees: list[ContactSchema] = Field(default_factory=list)
    recurrence: str | None
    reminders: list[EventReminderSchema] = Field(default_factory=list)


class EventListRangeSchema(Contract):
    start: datetime
    end: datetime


class EventListFilterSchema(Contract):
    attendee: list[str] | None = None
    query: str | None = None


class EventListSchema(Contract):
    range: EventListRangeSchema
    filter: EventListFilterSchema | None = None
    expand_recurring: bool = True
    limit: int | None = None


class EventRespondSchema(Contract):
    attendee_email: str
    status: EventStatus


class EventUpdateSchema(Contract):
    title: str | None = None
    start: datetime | None = None
    end: datetime | None = None
    all_day: bool | None = None
    timezone: str | None
    location: str | None
    description: str | None
    attendees: list[ContactSchema] = Field(default_factory=list)
    recurrence: str | None
    reminders: list[EventReminderSchema] = Field(default_factory=list)
