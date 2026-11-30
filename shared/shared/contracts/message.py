"""Contract of the message service: one function per task, which enqueues it and returns the job."""

from rq.job import Job

from shared.contracts.base import service
from shared.schemas.message import (
    MessageCreateSchema,
    MessageSearchSchema,
    MessageUpdateSchema,
)

call = service("message")


def message_create(body: MessageCreateSchema, path: str) -> Job:
    """Create a draft whose body file is stored at ``path``. Job result: ``MessageSchema``."""
    return call("message_create", body, path)


def message_delete(id: int) -> Job:
    """Delete a message without status events. Job result: the path of its file, or ``None``."""
    return call("message_delete", id, notify=False)     # caller uses wait_for


def message_get(id: int) -> Job:
    """Fetch one message. Job result: ``MessageSchema``."""
    return call("message_get", id)


def message_list(search: MessageSearchSchema) -> Job:
    """List the messages matching ``search``. Job result: ``list[MessageSchema]``."""
    return call("message_list", search)


def message_send(id: int) -> Job:
    """Mark a message as sent. Job result: ``MessageSchema``."""
    return call("message_send", id)                     # reported over the websocket


def message_update(id: int, body: MessageUpdateSchema, path: str | None = None) -> Job:
    """Replace a message's title, sender and recipients, and its file path if ``path`` is given.

    Job result: ``MessageSchema``.
    """
    return call("message_update", id, body, path)
