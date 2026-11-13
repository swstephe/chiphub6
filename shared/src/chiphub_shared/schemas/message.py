from datetime import datetime

from pydantic import Field

from chiphub_shared.schemas.base import Contract
from chiphub_shared.schemas.contact import ContactSchema


class MessageSchema(Contract):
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
    title: str
    path: str
    sender: ContactSchema
    recipients_to: list[ContactSchema] = Field(default_factory=list)
    recipients_cc: list[ContactSchema] = Field(default_factory=list)
    recipients_bcc: list[ContactSchema] = Field(default_factory=list)


class MessageSearchSchema(Contract):
    title: str | None = None
    sender: str | None = None
    recipients: list[str] | None = None


class MessageUpdateSchema(Contract):
    title: str
    path: str
    sender: ContactSchema
    recipients_to: list[ContactSchema] = Field(default_factory=list)
    recipients_cc: list[ContactSchema] = Field(default_factory=list)
    recipients_bcc: list[ContactSchema] = Field(default_factory=list)
