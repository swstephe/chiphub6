from chiphub_shared.queue import Job, Queue, redis
from chiphub_shared.schemas.message import (
    MessageCreateSchema,
    MessageSearchSchema,
    MessageUpdateSchema,
)
from chiphub_shared.task import enqueue

MODULE = "ms_message.tasks"
QUEUE_NAME = "message"
q = Queue(QUEUE_NAME, connection=redis)


def message_draft(body: MessageCreateSchema) -> Job:
    return enqueue(q, f"{MODULE}.message_draft", body.model_dump())


def message_delete(id: int) -> Job:
    return enqueue(q, f"{MODULE}.message_delete", id)


def message_get(id: int) -> Job:
    return enqueue(q, f"{MODULE}.message_get", id)


def message_list(search: MessageSearchSchema) -> Job:
    return enqueue(q, f"{MODULE}.message_list", search.model_dump())


def message_send(id: int) -> Job:
    return enqueue(q, f"{MODULE}.message_send", id)


def message_update(id: int, query: MessageUpdateSchema) -> Job:
    return enqueue(q, f"{MODULE}.message_update", id, query.model_dump())
