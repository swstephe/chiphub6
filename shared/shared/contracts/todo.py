from rq.job import Job

from shared.schemas.todo import (
    TodoCreateSchema,
    TodoUpdateSchema,
)
from shared.contracts.base import service

call = service("todo")


def todo_complete(id: int, done: bool = True) -> Job:
    return call("todo_complete", id, done)


def todo_create(item: TodoCreateSchema) -> Job:
    return call("todo_create", item)


def todo_delete(id: int) -> Job:
    return call("todo_delete", id)


def todo_get(id: int) -> Job:
    return call("todo_get", id)


def todo_list(search: str | None = None) -> Job:
    return call("todo_list", search)


def todo_update(id: int, item: TodoUpdateSchema) -> Job:
    return call("todo_update", id, item)
