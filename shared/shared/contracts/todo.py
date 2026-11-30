"""Contract of the todo service: one function per task, which enqueues it and returns the job."""

from rq.job import Job

from shared.contracts.base import service
from shared.schemas.todo import (
    TodoCreateSchema,
    TodoUpdateSchema,
)

call = service("todo")


def todo_complete(id: int, done: bool = True) -> Job:
    """Mark a todo done, or not done with ``done=False``. Job result: ``TodoSchema``."""
    return call("todo_complete", id, done)


def todo_create(item: TodoCreateSchema) -> Job:
    """Create a todo. Job result: ``TodoSchema``."""
    return call("todo_create", item)


def todo_delete(id: int) -> Job:
    """Delete a todo, if it exists. Job result: ``None``."""
    return call("todo_delete", id)


def todo_get(id: int) -> Job:
    """Fetch one todo. Job result: ``TodoSchema``."""
    return call("todo_get", id)


def todo_list(search: str | None = None) -> Job:
    """List todos, only those containing ``search`` if given. Job result: ``list[TodoSchema]``."""
    return call("todo_list", search)


def todo_update(id: int, item: TodoUpdateSchema) -> Job:
    """Change a todo's text. Job result: ``TodoSchema``."""
    return call("todo_update", id, item)
