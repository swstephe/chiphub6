from chiphub_shared.queue import Job, Queue, redis
from chiphub_shared.schemas.event import (
    EventCreateSchema,
    EventSearchSchema,
    EventRespondSchema,
    EventUpdateSchema,
)
from chiphub_shared.task import enqueue

MODULE = "ms_event.tasks"
QUEUE_NAME = "event"
q = Queue(QUEUE_NAME, connection=redis)


def event_create(body: EventCreateSchema) -> Job:
    return enqueue(q, f"{MODULE}.event_create", body.model_dump())


def event_delete(id: int) -> Job:
    return enqueue(q, f"{MODULE}.event_delete", id)


def event_get(id: int) -> Job:
    return enqueue(q, f"{MODULE}.event_get", id)


def event_list(search: EventSearchSchema) -> Job:
    return enqueue(q, f"{MODULE}.event_list", search.model_dump())


def event_respond(id: int, query: EventRespondSchema) -> Job:
    return enqueue(q, f"{MODULE}.event_respond", id, query.model_dump())


def event_update(id: int, body: EventUpdateSchema) -> Job:
    return enqueue(q, f"{MODULE}.event_update", id, body.model_dump())
