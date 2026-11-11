from datetime import datetime, timezone
from sqlmodel import select

from chiphub_shared.schemas.todo import TodoCreateSchema, TodoListSchema, TodoUpdateSchema
from chiphub_shared.models.base import db
from chiphub_shared.models.todo import TodoModel


def todo_create(body: TodoCreateSchema) -> TodoModel:
    item = TodoModel(**body.model_dump())
    with db() as session:
        session.add(item)
        session.commit()
        session.refresh(item)
    return item


def todo_get(id: int) -> TodoModel | None:
    with db() as session:
        return session.get(TodoModel, id)


def todo_list(body: TodoListSchema | None = None) -> list[TodoModel]:
    query = select(TodoModel)
    if body:
        if body.filter:
            if body.filter.done is not None:
                query = query.where(TodoModel.done == body.filter.done)
            if body.filter.list_id is not None:
                query = query.where(TodoModel.todo_list_id == body.filter.list_id)
            if body.filter.tag is not None:
                query = query.where(TodoModel.tag == body.filter.tag)
            if body.filter.due_before is not None:
                query = query.where(TodoModel.due <= body.filter.due_before)
            if body.filter.due_after is not None:
                query = query.where(TodoModel.due >= body.filter.due_after)
        if body.limit is not None:
            query = query.limit(body.limit)
    query.order_by(TodoModel.created_at.desc())
    with db() as session:
        return session.exec(query).all()


def todo_update(id: int, body: TodoUpdateSchema) -> TodoModel | None:
    with db() as session:
        item = session.get(TodoModel, id)
        if not item:
            return None
        if body.title:
            item.title = body.title
        item.notes = body.notes
        item.done = body.done
        item.completed_at = body.completed_at
        item.due = body.due
        item.priority = body.priority
        session.commit()
        session.refresh(item)
        return item


def todo_complete(id: int) -> TodoModel | None:
    with db() as session:
        item = session.get(TodoModel, id)
        if item:
            item.done = True
            item.completed_at = datetime.now(timezone.utc)
            session.commit()
            session.refresh(item)
        return item


def todo_delete(id: int):
    with db() as session:
        item = session.get(TodoModel, id)
        item.delete()
        session.commit()
