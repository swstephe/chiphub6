from pydantic import validate_call

from chiphub_shared.queue import Job, Queue, redis
from chiphub_shared.schemas.contact import (
    ContactCreateSchema,
    ContactSearchSchema,
    ContactUpdateSchema,
)
from chiphub_shared.task import enqueue

MODULE = "ms_contact.tasks"
QUEUE_NAME = "contact"
q = Queue(QUEUE_NAME, connection=redis)


@validate_call
def contact_create(body: ContactCreateSchema) -> Job:
    return enqueue(q, f"{MODULE}.contact_create", body.model_dump(mode="json"))


@validate_call
def contact_delete(id: int) -> Job:
    return enqueue(q, f"{MODULE}.contact_delete", id)


@validate_call
def contact_get(id: int) -> Job:
    return enqueue(q, f"{MODULE}.contact_get", id)


@validate_call
def contact_list(search: ContactSearchSchema) -> Job:
    return enqueue(q, f"{MODULE}.contact_list", search.model_dump())


@validate_call
def contact_update(id: int, body: ContactUpdateSchema) -> Job:
    return enqueue(q, f"{MODULE}.contact_update", id, body.model_dump())
