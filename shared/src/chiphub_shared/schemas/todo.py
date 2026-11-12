from datetime import datetime

from chiphub_shared.schemas.base import Contract


class TodoCreateSchema(Contract):
    item: str | None = None


class TodoSchema(Contract):
    id: int
    item: str
    done: bool
    completed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class TodoUpdateSchema(Contract):
    item: str
