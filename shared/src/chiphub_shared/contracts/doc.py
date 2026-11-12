from chiphub_shared.queue import Job, Queue, redis
from chiphub_shared.schemas.doc import (
    DocCreateSchema,
    DocSearchSchema,
    DocUpdateSchema,
)
from chiphub_shared.task import enqueue

MODULE = "ms_doc.tasks"
QUEUE_NAME = "doc"
q = Queue(QUEUE_NAME, connection=redis)


def doc_create(body: DocCreateSchema) -> Job:
    return enqueue(q, f"{MODULE}.doc_create", body.model_dump())


def doc_delete(id: int) -> Job:
    return enqueue(q, f"{MODULE}.doc_delete", id)


def doc_get(id: int) -> Job:
    return enqueue(q, f"{MODULE}.doc_get", id)


def doc_list(search: DocSearchSchema) -> Job:
    return enqueue(q, f"{MODULE}.doc_list", search.model_dump())


def doc_update(id: int, body: DocUpdateSchema) -> Job:
    return enqueue(q, f"{MODULE}.doc_update", id, body.model_dump())
