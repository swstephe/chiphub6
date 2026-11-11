from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import Field

from chiphub_shared.schemas.base import ApiFileSchema, Contract
from chiphub_shared.schemas.contact import ContactSchema


class MessageStatus(str, Enum):
    SENT = "S"
    RECEIVED = "R"


class MessageSchema(Contract):
    id: int
    thread: str
    status: MessageStatus = Field(default=MessageStatus.SENT)
    folder: str = "inbox"
    message_from: ContactSchema
    to: list[ContactSchema] = Field(default_factory=list)
    cc: list[ContactSchema] = Field(default_factory=list)
    bcc: list[ContactSchema] = Field(default_factory=list)
    body: ApiFileSchema
    attachments: list[ApiFileSchema] = Field(default_factory=list)
    in_reply_to: Optional["MessageSchema"] = None
    read: bool = False
    sent_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class MessageCreateSchema(Contract):
    thread: str
    status: MessageStatus = Field(default=MessageStatus.SENT)
    folder: str = "inbox"
    message_from: str
    to: list[str] = Field(default_factory=list)
    cc: list[str] = Field(default_factory=list)
    bcc: list[str] = Field(default_factory=list)
    body_id: int
    attachments: list[int] = Field(default_factory=list)
    in_reply_to: Optional[int] = None
    read: bool = False


class MessageListFilterSchema(Contract):
    folder: str = "inbox"
    message_from: str | None = None
    unread: bool | None = None
    thread_id: int | None = None
    query: str | None = None
    after: datetime | None = None
    before: datetime | None = None


class MessageListSchema(Contract):
    filter: MessageListFilterSchema | None = None
    limit: int | None = None


class MessageUpdateSchema(Contract):
    thread: str | None = None
    status: MessageStatus | None = None
    folder: str | None = None
    message_from: str | None = None
    to: list[str] | None = None
    cc: list[str] | None = None
    bcc: list[str] | None = None
    body_id: int | None = None
    attachments: list[int] | None = None
    in_reply_to: int | None = None
    read: bool | None = None
