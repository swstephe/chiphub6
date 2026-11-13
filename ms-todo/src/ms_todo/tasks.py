from datetime import datetime, timezone

from pydantic import validate_call
from sqlmodel import col, select

from chiphub_shared.errors import EntityNotFoundError
from chiphub_shared.schemas.todo import (
    TodoCreateSchema,
    TodoSchema,
    TodoUpdateSchema
)
from chiphub_shared.models.base import db
from chiphub_shared.models.todo import ItemModel


@validate_call
def todo_create(body: TodoCreateSchema) -> TodoSchema:
    item = ItemModel(**body.model_dump())
    with db() as session:
        session.add(item)
        session.commit()
        session.refresh(item)
    return TodoSchema.model_validate(item)


@validate_call
def todo_get(id: int) -> TodoSchema:
    with db() as session:
        item = session.get(ItemModel, id)
        if not item:
            raise EntityNotFoundError()
        return TodoSchema.model_validate(item)


@validate_call
def todo_list(search: str | None = None) -> list[TodoSchema]:
    q = select(ItemModel).order_by(col(ItemModel.created_at).desc())
    if search:
        q = q.where(col(ItemModel.item).ilike(f"%{search}%"))
    with db() as session:
        return [
            TodoSchema.model_validate(item)
            for item in session.exec(q).all()
        ]


@validate_call
def todo_update(id: int, body: TodoUpdateSchema) -> TodoSchema:
    with db() as session:
        item = session.get(ItemModel, id)
        if not item:
            raise EntityNotFoundError()
        item.item = body.item
        session.commit()
        session.refresh(item)
        return TodoSchema.model_validate(item)


@validate_call
def todo_complete(id: int) -> TodoSchema:
    with db() as session:
        item = session.get(ItemModel, id)
        if not item:
            raise EntityNotFoundError()
        item.done = True
        item.completed_at = datetime.now(timezone.utc)
        session.commit()
        session.refresh(item)
        return TodoSchema.model_validate(item)


def todo_delete(id: int):
    with db() as session:
        item = session.get(ItemModel, id)
        if not item:
            raise EntityNotFoundError()
        session.delete(item)
        session.commit()
