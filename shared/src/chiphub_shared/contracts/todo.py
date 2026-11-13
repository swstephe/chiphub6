from chiphub_shared.schemas.todo import (
    TodoCreateSchema,
    TodoUpdateSchema,
)
from chiphub_shared.queue import Job, Queue, redis
from chiphub_shared.task import enqueue

MODULE = "ms_todo.tasks"
QUEUE_NAME = "todo"
q = Queue(QUEUE_NAME, connection=redis)


def todo_complete(id: int) -> Job:
    return enqueue(q, f"{MODULE}.todo_complete", id)


def todo_create(item: TodoCreateSchema) -> Job:
    return enqueue(q, f"{MODULE}.todo_create", item.model_dump())


def todo_delete(id: int) -> Job:
    return enqueue(q, f"{MODULE}.todo_delete", id)


def todo_get(id: int) -> Job:
    return enqueue(q, f"{MODULE}.todo_get", id)


def todo_list(search: str | None = None) -> Job:
    return enqueue(q, f"{MODULE}.todo_list", search)


def todo_update(id: int, item: TodoUpdateSchema) -> Job:
    return enqueue(q, f"{MODULE}.todo_update", id, item.model_dump())
