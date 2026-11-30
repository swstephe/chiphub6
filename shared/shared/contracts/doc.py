"""Contract of the doc service: one function per task, which enqueues it and returns the job."""

from rq.job import Job

from shared.contracts.base import service
from shared.schemas.doc import (
    DocCreateSchema,
    DocSearchSchema,
    DocUpdateSchema,
)

call = service("doc")


def doc_create(body: DocCreateSchema, path: str) -> Job:
    """Create a doc whose file is already stored at ``path``. Job result: ``DocSchema``."""
    return call("doc_create", body, path)


def doc_delete(id: int) -> Job:
    """Delete a doc. Job result: the path of its file, for the caller to remove, or ``None``."""
    return call("doc_delete", id)


def doc_get(id: int) -> Job:
    """Fetch one doc. Job result: ``DocSchema``."""
    return call("doc_get", id)


def doc_list(search: DocSearchSchema) -> Job:
    """List the docs matching ``search``. Job result: ``list[DocSchema]``."""
    return call("doc_list", search)


def doc_update(id: int, body: DocUpdateSchema, path: str | None = None) -> Job:
    """Change a doc's title, and its file path if ``path`` is given. Job result: ``DocSchema``."""
    return call("doc_update", id, body, path)
