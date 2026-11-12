from datetime import datetime, timezone

from sqlmodel import col, select

from chiphub_shared.errors import EntityNotFoundError
from chiphub_shared.schemas.todo import (
    TodoCreateSchema,
    TodoUpdateSchema
)
from chiphub_shared.models.base import db
from chiphub_shared.models.todo import ItemModel


def todo_create(body: TodoCreateSchema) -> ItemModel:
    item = ItemModel(**body.model_dump())
    with db() as session:
        session.add(item)
        session.commit()
        session.refresh()
    return item


def todo_get(id: int) -> ItemModel:
    with db() as session:
        item = session.get(ItemModel, id)
        if not item:
            raise EntityNotFoundError()
        return item


def todo_list(search: str) -> list[ItemModel]:
    q = select(ItemModel).order_by(col(ItemModel.created_at).desc())
    if search:
        q = q.where(col(ItemModel.item).ilike(f"%{search}%"))
    with db() as session:
        return session.exec(q).all()


def todo_update(id: int, body: TodoUpdateSchema) -> ItemModel:
    with db() as session:
        item = session.get(ItemModel, id)
        if not item:
            raise EntityNotFoundError()
        item.item = body.item
        session.commit()
        session.refresh()
        return item


def todo_complete(id: int) -> ItemModel:
    with db() as session:
        item = session.get(ItemModel, id)
        if not item:
            raise EntityNotFoundError()
        item.done = True
        item.completed_at = datetime.now(timezone.utc)
        session.commit()
        session.refresh(item)
        return item


def todo_delete(id: int):
    with db() as session:
        item = session.get(ItemModel, id)
        if not item:
            raise EntityNotFoundError()
        session.delete(item)
        session.commit()
