from datetime import datetime

from shared.schemas.base import Contract


class DocSchema(Contract):
    id: int
    title: str
    path: str
    created_at: datetime
    updated_at: datetime


class DocCreateSchema(Contract):
    title: str
    path: str


class DocSearchSchema(Contract):
    title: str | None = None


class DocUpdateSchema(Contract):
    title: str
    path: str
