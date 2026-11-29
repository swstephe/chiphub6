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
    return call("event_create", body)


def event_delete(id: int) -> Job:
    return call("event_delete", id)


def event_get(id: int) -> Job:
    return call("event_get", id)


def event_list(search: EventSearchSchema) -> Job:
    return call("event_list", search)


def event_respond(id: int, query: EventRespondSchema) -> Job:
    return call("event_respond", id, query)


def event_update(id: int, body: EventUpdateSchema) -> Job:
    return call("event_update", id, body)
