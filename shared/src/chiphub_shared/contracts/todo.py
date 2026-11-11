from chiphub_shared.schemas.todo import (
    TodoCreateSchema,
    TodoSchema,
    TodoListSchema,
    TodoUpdateSchema,
)
from chiphub_shared.queue import Job, Queue, redis

MODULE = "ms_todo.tasks"
QUEUE_NAME = "todo"
q = Queue(QUEUE_NAME, connection=redis)


def todo_create(item: TodoCreateSchema) -> Job:
    return q.enqueue(f"{MODULE}.todo_create", item.model_dump())


def todo_get(id: int) -> Job:
    return q.enqueue(f"{MODULE}.todo_get", id)


def todo_list(query: TodoListSchema) -> Job:
    return q.enqueue(f"{MODULE}.todo_list", query.model_dump())


def todo_update(id: int, item: TodoUpdateSchema) -> Job:
    return q.enqueue(f"{MODULE}.todo_update", id, item.model_dump())


def todo_complete(id: int) -> Job:
    return q.enqueue(f"{MODULE}.todo_complete", id)


def todo_delete(id: int) -> Job:
    return q.enqueue(f"{MODULE}.todo_delete", id)
