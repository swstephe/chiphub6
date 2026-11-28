from ninja import Status

from api.ninja import Router
from shared.contracts import todo
from shared.contracts.base import wait_for
from shared.schemas.todo import (
    TodoCreateSchema,
    TodoSchema,
    TodoUpdateSchema,
)

router = Router(tags=["todo"])


@router.get("/", response=list[TodoSchema])
def todo_list(request, search: str | None = None):
    return wait_for(todo.todo_list())


@router.post("/", response=TodoSchema)
def todo_create(request, item: TodoCreateSchema):
    return wait_for(todo.todo_create(item))


@router.get("/{int:id}/", response=TodoSchema)
def todo_get(request, id: int):
    return wait_for(todo.todo_get(id))


@router.post("/{int:id}/complete/", response=TodoSchema)
def todo_complete(request, id: int):
    return wait_for(todo.todo_complete(id))


@router.put("/{int:id}/", response=TodoSchema)
def todo_update(request, id: int, item: TodoUpdateSchema):
    return wait_for(todo.todo_update(id, item))


@router.delete("/{int:id}/", response={204: None})
def todo_delete(request, id: int):
    wait_for(todo.todo_delete(id))
    return Status(204, None)
