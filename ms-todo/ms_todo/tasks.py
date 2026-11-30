"""Tasks of the todo service, run by its worker from the ``todo`` RQ queue.

Callers do not import this module: they go through ``shared.contracts.todo``.
"""

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from pydantic import validate_call

from shared.schemas.todo import (
    TodoCreateSchema,
    TodoSchema,
    TodoUpdateSchema
)
from shared.todo.models import ItemModel


@validate_call
@transaction.atomic
def todo_create(body: TodoCreateSchema) -> TodoSchema:
    """Store a new todo."""
    item = ItemModel.objects.create(**body.model_dump())
    item.refresh_from_db()
    return TodoSchema.model_validate(item)


def todo_get(id: int) -> TodoSchema:
    """Return one todo; raises if it does not exist."""
    item = ItemModel.objects.get(pk=id)
    return TodoSchema.model_validate(item)


@validate_call
def todo_list(search: str | None = None) -> list[TodoSchema]:
    """Return the todos containing the search text, newest first."""
    query = Q()
    if search:
        query &= Q(item__icontains=search)
    return [
        TodoSchema.model_validate(row)
        for row in ItemModel.objects.filter(query).order_by("-created_at")
    ]


@validate_call
@transaction.atomic
def todo_update(id: int, body: TodoUpdateSchema) -> TodoSchema:
    """Change a todo's text."""
    item = ItemModel.objects.get(pk=id)
    item.item = body.item
    item.save()
    item.refresh_from_db()
    return TodoSchema.model_validate(item)


@validate_call
@transaction.atomic
def todo_complete(id: int, done: bool = True) -> TodoSchema:
    """Mark a todo done, recording when, or not done."""
    item = ItemModel.objects.get(pk=id)
    item.done = done
    item.completed_at = timezone.now() if done else None
    item.save()
    item.refresh_from_db()
    return TodoSchema.model_validate(item)


def todo_delete(id: int):
    """Delete a todo, if it exists."""
    ItemModel.objects.filter(id=id).delete()
