"""Contract of the event service: one function per task, which enqueues it and returns the job."""

from rq.job import Job

from shared.contracts.base import service
from shared.schemas.event import (
    EventCreateSchema,
    EventSearchSchema,
    EventRespondSchema,
    EventUpdateSchema,
)

call = service("event")


def event_create(body: EventCreateSchema) -> Job:
    """Create an event. Job result: ``EventSchema``."""
    return call("event_create", body)


def event_delete(id: int) -> Job:
    """Delete an event, if it exists. Job result: ``None``."""
    return call("event_delete", id)


def event_get(id: int) -> Job:
    """Fetch one event. Job result: ``EventSchema``."""
    return call("event_get", id)


def event_list(search: EventSearchSchema) -> Job:
    """List the events matching ``search``. Job result: ``list[EventSchema]``."""
    return call("event_list", search)


def event_respond(id: int, query: EventRespondSchema) -> Job:
    """Record an attendee's reply to an event. Job result: ``EventSchema``."""
    return call("event_respond", id, query)


def event_update(id: int, body: EventUpdateSchema) -> Job:
    """Replace an event's fields and attendees. Job result: ``EventSchema``."""
    return call("event_update", id, body)
