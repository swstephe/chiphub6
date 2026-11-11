from datetime import datetime

from pydantic import Field

from chiphub_shared.schemas.base import Contract

class ContactEmailSchema(Contract):
    address: str
    label: str | None


class ContactNameSchema(Contract):
    given: str | None = None
    family: str | None = None


class ContactPhoneSchema(Contract):
    number: str | None = None
    label: str | None = None


class ContactSchema(Contract):
    id: int
    name: ContactNameSchema | None = None
    emails: list[ContactEmailSchema] | None = Field(default=None)
    phones: list[ContactPhoneSchema] | None = Field(default=None)
    company: str | None = None
    notes: str | None = None
    tags: list[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class ContactCreateSchema(Contract):
    name: ContactNameSchema
    emails: list[ContactEmailSchema] | None = Field(default=None)
    phones: list[ContactPhoneSchema] | None = Field(default=None)
    company: str | None = None
    notes: str | None = None
    tags: list[str] = Field(default_factory=list)


class ContactUpdateSchema(Contract):
    name: ContactNameSchema | None = None
    emails: list[ContactEmailSchema] | None = Field(default=None)
    phones: list[ContactPhoneSchema] | None = Field(default=None)
    company: str | None = None
    notes: str | None = None
    tags: list[str] = Field(default_factory=list)


class ContactListFilterSchema(Contract):
    tag: str | None = None
    company: str | None = None


class ContactListSchema(Contract):
    filter: ContactListFilterSchema | None = None
    limit: int | None = None


class ContactSearchSchema(Contract):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
