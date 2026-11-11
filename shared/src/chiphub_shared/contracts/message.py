from chiphub_shared.schemas.message import (
    MessageCreateSchema,
    MessageListSchema,
    MessageUpdateSchema,
)
from chiphub_shared.queue import Job, Queue, redis

MODULE = "ms_message.tasks"
QUEUE_NAME = "message"
q = Queue(QUEUE_NAME, connection=redis)


def message_draft(body: MessageCreateSchema) -> Job:
    return q.enqueue(f"{MODULE}.message_create", body.model_dump())


def message_send(id: int) -> Job:
    return q.enqueue(f"{MODULE}.message_send", id)


def message_get(id: int) -> Job:
    return q.enqueue(f"{MODULE}.message_get", id)


def message_list(query: MessageListSchema) -> Job:
    return q.enqueue(f"{MODULE}.message_list", query.model_dump())


def message_update(id: int, query: MessageUpdateSchema) -> Job:
    return q.enqueue(f"{MODULE}.message_update", id, query.model_dump())


def message_delete(id: int) -> Job:
    return q.enqueue(f"{MODULE}.message_delete", id)
