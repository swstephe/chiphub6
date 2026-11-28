from datetime import datetime

from shared.schemas.base import Contract

class ContactSchema(Contract):
    id: int
    name: str
    email: str | None = None
    created_at: datetime
    updated_at: datetime | None = None


class ContactCreateSchema(Contract):
    name: str
    email: str


class ContactSearchSchema(Contract):
    name: str | None = None
    email: str | None = None


class ContactUpdateSchema(Contract):
    name: str
    email: str
