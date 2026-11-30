"""Schemas of the todo service."""

from datetime import datetime

from shared.schemas.base import Contract


class TodoCreateSchema(Contract):
    """The fields needed to create a todo."""

    item: str | None = None


class TodoSchema(Contract):
    """A stored todo."""

    id: int
    item: str | None = None
    done: bool
    completed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class TodoUpdateSchema(Contract):
    """New text for a todo."""

    item: str
