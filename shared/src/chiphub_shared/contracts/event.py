from chiphub_shared.schemas.event import (
    EventCreateSchema,
    EventListSchema,
    EventRespondSchema,
    EventUpdateSchema,
)
from chiphub_shared.queue import Job, Queue, redis

MODULE = "ms_event.tasks"
QUEUE_NAME = "event"
q = Queue(QUEUE_NAME, connection=redis)


def event_create(body: EventCreateSchema) -> Job:
    return q.enqueue(f"{MODULE}.event_create", body.model_dump())


def event_get(id: int) -> Job:
    return q.enqueue(f"{MODULE}.event_get", id)


def event_list(query: EventListSchema) -> Job:
    return q.enqueue(f"{MODULE}.event_list", query.model_dump())


def event_update(id: int, body: EventUpdateSchema) -> Job:
    return q.enqueue(f"{MODULE}.event_update", id, body.model_dump())


def event_respond(id: int, query: EventRespondSchema) -> Job:
    return q.enqueue(f"{MODULE}.event_respond", id, query.model_dump())


def event_delete(id: int) -> Job:
    return q.enqueue(f"{MODULE}.event_delete", id)
