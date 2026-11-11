from chiphub_shared.schemas.doc import (
    DocCreateSchema,
    DocListSchema,
    DocUpdateSchema,
    DocVersionSchema,
)
from chiphub_shared.queue import Job, Queue, redis

MODULE = "ms_doc.tasks"
QUEUE_NAME = "doc"
q = Queue(QUEUE_NAME, connection=redis)


def doc_create(body: DocCreateSchema) -> Job:
    return q.enqueue(f"{MODULE}.doc_create", body.dict())


def doc_delete(id: int) -> Job:
    return q.enqueue(f"{MODULE}.doc_delete", id)


def doc_get(id: int) -> Job:
    return q.enqueue(f"{MODULE}.doc_get", id)


def doc_list(query: DocListSchema) -> Job:
    return q.enqueue(f"{MODULE}.doc_list", query.dict())


def doc_update(id: int, body: DocUpdateSchema) -> Job:
    return q.enqueue(f"{MODULE}.doc_update", id, body.dict())


def doc_versions(id: int, query: DocVersionSchema) -> Job:
    return q.enqueue(f"{MODULE}.doc_versions", id, query.dict())
