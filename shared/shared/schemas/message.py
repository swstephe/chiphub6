"""Schemas of the message service."""

from datetime import datetime

from pydantic import Field

from shared.schemas.base import Contract
from shared.schemas.contact import ContactSchema


class MessageSchema(Contract):
    """A stored message. ``path`` locates its body file in the object store."""

    id: int
    title: str
    path: str
    sender: ContactSchema
    sent: bool = False
    recipients_to: list[ContactSchema] = Field(default_factory=list)
    recipients_cc: list[ContactSchema] = Field(default_factory=list)
    recipients_bcc: list[ContactSchema] = Field(default_factory=list)
    sent_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class MessageCreateSchema(Contract):
    """The fields needed to create a draft: the sender's contact id, recipients by email or name."""

    title: str
    sender: str
    recipients_to: list[str] = Field(default_factory=list)
    recipients_cc: list[str] = Field(default_factory=list)
    recipients_bcc: list[str] = Field(default_factory=list)


class MessageSearchSchema(Contract):
    """List filter: text in the title, sender name or email, To/Cc recipient names or emails."""

    title: str | None = None
    sender: str | None = None
    recipients: list[str] | None = None


class MessageUpdateSchema(Contract):
    """New values for a message. Sender and recipients are whole contacts."""

    title: str
    sender: ContactSchema
    recipients_to: list[ContactSchema] = Field(default_factory=list)
    recipients_cc: list[ContactSchema] = Field(default_factory=list)
    recipients_bcc: list[ContactSchema] = Field(default_factory=list)
