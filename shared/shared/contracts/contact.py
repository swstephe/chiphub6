from rq.job import Job

from shared.contracts.base import service
from shared.schemas.contact import (
    ContactCreateSchema,
    ContactSearchSchema,
    ContactUpdateSchema,
)

call = service("contact")


def contact_create(body: ContactCreateSchema) -> Job:
    return call("contact_create", body)


def contact_delete(id: int) -> Job:
    return call("contact_delete", id)


def contact_get(id: int) -> Job:
    return call("contact_get", id)


def contact_list(search: ContactSearchSchema) -> Job:
    return call("contact_list", search)


def contact_update(id: int, body: ContactUpdateSchema) -> Job:
    return call("contact_update", id, body)
