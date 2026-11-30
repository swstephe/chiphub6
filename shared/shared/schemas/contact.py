"""Schemas of the contact service."""

from datetime import datetime

from shared.schemas.base import Contract


class ContactSchema(Contract):
    """A stored contact."""

    id: int
    name: str
    email: str | None = None
    created_at: datetime
    updated_at: datetime | None = None


class ContactCreateSchema(Contract):
    """The fields needed to create a contact."""

    name: str
    email: str


class ContactSearchSchema(Contract):
    """List filter: contacts whose name or email contains the given text."""

    name: str | None = None
    email: str | None = None


class ContactUpdateSchema(Contract):
    """New values for a contact."""

    name: str
    email: str
