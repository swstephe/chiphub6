from rq.job import Job

from shared.contracts.base import service
from shared.schemas.message import (
    MessageCreateSchema,
    MessageSearchSchema,
    MessageUpdateSchema,
)

call = service("message")


def message_create(body: MessageCreateSchema, path: str) -> Job:
    return call("message_create", body, path)


def message_delete(id: int) -> Job:
    return call("message_delete", id, notify=False)     # caller uses wait_for


def message_get(id: int) -> Job:
    return call("message_get", id)


def message_list(search: MessageSearchSchema) -> Job:
    return call("message_list", search)


def message_send(id: int) -> Job:
    return call("message_send", id)                     # reported over the websocket


def message_update(id: int, body: MessageUpdateSchema, path: str | None = None) -> Job:
    return call("message_update", id, body, path)
