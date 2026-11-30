"""Contract of the contact service: one function per task, which enqueues it and returns the job."""

from rq.job import Job

from shared.contracts.base import service
from shared.schemas.contact import (
    ContactCreateSchema,
    ContactSearchSchema,
    ContactUpdateSchema,
)

call = service("contact")


def contact_create(body: ContactCreateSchema) -> Job:
    """Create a contact. Job result: ``ContactSchema``."""
    return call("contact_create", body)


def contact_delete(id: int) -> Job:
    """Delete a contact, if it exists. Job result: ``None``."""
    return call("contact_delete", id)


def contact_get(id: int) -> Job:
    """Fetch one contact. Job result: ``ContactSchema``."""
    return call("contact_get", id)


def contact_list(search: ContactSearchSchema) -> Job:
    """List the contacts matching ``search``. Job result: ``list[ContactSchema]``."""
    return call("contact_list", search)


def contact_update(id: int, body: ContactUpdateSchema) -> Job:
    """Replace a contact's fields. Job result: ``ContactSchema``."""
    return call("contact_update", id, body)
