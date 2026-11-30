from rq.job import Job

from shared.contracts.base import service
from shared.schemas.doc import (
    DocCreateSchema,
    DocSearchSchema,
    DocUpdateSchema,
)

call = service("doc")


def doc_create(body: DocCreateSchema, path: str) -> Job:
    return call("doc_create", body, path)


def doc_delete(id: int) -> Job:
    return call("doc_delete", id)


def doc_get(id: int) -> Job:
    return call("doc_get", id)


def doc_list(search: DocSearchSchema) -> Job:
    return call("doc_list", search)


def doc_update(id: int, body: DocUpdateSchema, path: str | None = None) -> Job:
    return call("doc_update", id, body, path)
