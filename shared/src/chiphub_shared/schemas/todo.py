from datetime import date, datetime
from enum import Enum
from typing import Literal

from chiphub_shared.schemas.base import Contract


class Priority(str, Enum):
    NORMAL = "N"
    HIGH = "H"
    LOW = "L"


class TodoCreateSchema(Contract):
    title: str
    notes: str | None
    due: date | datetime | None = None
    priority: Literal["low", "normal", "high"] = "normal"
    tags: list[str] | None = None
    list_id: int | None = None


class TodoListFilterSchema(Contract):
    done: bool | None = None
    list_id: int | None = None
    tag: str | None = None
    due_before: date | datetime | None = None
    due_after: date | datetime | None = None


class TodoListSchema(Contract):
    filter: TodoListFilterSchema | None = None
    limit: int | None = None


class TodoSchema(Contract):
    id: int
    title: str
    notes: str | None = None
    done: bool = False
    completed_at: datetime | None = None
    due: date | None = None
    priority: Priority = Priority.NORMAL
    created_at: datetime
    updated_at: datetime


class TodoUpdateSchema(Contract):
    title: str | None = None
    notes: str | None = None
    done: bool | None = None
    completed_at: datetime | None = None
    due: date | datetime | None = None
    priority: Priority | None = None
