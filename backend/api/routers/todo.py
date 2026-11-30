"""HTTP routes of the todo service. Each calls the contract and waits for the worker's result."""

from ninja import Router

from shared.contracts import todo
from shared.contracts.base import wait_for
from shared.schemas.todo import (
    TodoCreateSchema,
    TodoSchema,
    TodoUpdateSchema,
)

router = Router(tags=["todo"], by_alias=True)


@router.get("/", response=list[TodoSchema])
def todo_list(request, search: str | None = None):
    """List todos, optionally only those containing ``search``."""
    return wait_for(todo.todo_list(search))


@router.post("/", response=TodoSchema)
def todo_create(request, item: TodoCreateSchema):
    """Create a todo."""
    return wait_for(todo.todo_create(item))


@router.get("/{int:id}/", response=TodoSchema)
def todo_get(request, id: int):
    """Return one todo."""
    return wait_for(todo.todo_get(id))


@router.post("/{int:id}/complete/", response=TodoSchema)
def todo_complete(request, id: int, done: bool = True):
    """Mark a todo done, or not done with ``?done=false``."""
    return wait_for(todo.todo_complete(id, done))


@router.put("/{int:id}/", response=TodoSchema)
def todo_update(request, id: int, item: TodoUpdateSchema):
    """Change a todo's text."""
    return wait_for(todo.todo_update(id, item))


@router.delete("/{int:id}/", response={204: None})
def todo_delete(request, id: int):
    """Delete a todo."""
    wait_for(todo.todo_delete(id))
