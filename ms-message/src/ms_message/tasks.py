from datetime import datetime, timezone

from pydantic import validate_call
from sqlalchemy import or_
from sqlmodel import col, select

from chiphub_shared.errors import EntityNotFoundError
from chiphub_shared.models.base import db
from chiphub_shared.models.contact import ContactModel
from chiphub_shared.models.message import MessageModel, MessageRecipientModel
from chiphub_shared.schemas.message import (
    MessageCreateSchema,
    MessageSchema,
    MessageSearchSchema,
    MessageUpdateSchema,
)


@validate_call
def message_create(body: MessageCreateSchema) -> MessageSchema:
    message = MessageModel(**body.model_dump())
    with db() as session:
        session.add(message)
        session.commit()
        session.refresh(message)
    return MessageSchema.model_validate(message)


@validate_call
def message_get(id: int) -> MessageSchema:
    with db() as session:
        message = session.get(MessageModel, id)
        if not message:
            raise EntityNotFoundError()
        return MessageSchema.model_validate(message)


@validate_call
def message_list(search: MessageSearchSchema) -> list[MessageSchema]:
    q = select(MessageModel).order_by(col(MessageModel.created_at).desc())
    if search.title:
        q = q.where(col(MessageModel.title).contains(search.title))
    if search.sender or search.recipients:
        q = (
            q
            .join(
                MessageRecipientModel,
                col(MessageRecipientModel.message_id) == col(MessageModel.id)
            )
            .join(
                ContactModel,
                col(MessageRecipientModel.contact_id) == col(ContactModel.id)
            )
        )
        if search.sender:
            q = q.where(
                or_(
                    col(ContactModel.name).ilike(f"%{search.sender}%"),
                    col(ContactModel.email).ilike(f"%{search.sender}%"),
                ),
                col(MessageRecipientModel.kind) == "TO"
            )
        if search.recipients:
            q = q.where(
                *[
                    or_(
                        col(ContactModel.name).ilike(f"%{recipient}%"),
                        col(ContactModel.email).ilike(f"%{recipient}%")
                    )
                    for recipient in search.recipients
                ]
            )
    with db() as session:
        return [
            MessageSchema.model_validate(message)
            for message in session.exec(q).all()
        ]


@validate_call
def message_send(id: int) -> MessageSchema:
    with db() as session:
        message = session.get(MessageModel, id)
        if message is None:
            raise EntityNotFoundError()
        message.sent = True
        message.sent_at = datetime.now(timezone.utc)
        session.commit()
        session.refresh(message)
        return MessageSchema.model_validate(message)


@validate_call
def message_update(id: int, body: MessageUpdateSchema) -> MessageSchema:
    message_data = body.model_dump(exclude_unset=True)
    with db() as session:
        message = session.get(MessageModel, id)
        if message is None:
            raise EntityNotFoundError()
        for key, value in message_data:
            setattr(message, key, value)
        session.commit()
        session.refresh(message)
        return MessageSchema.model_validate(message)


def message_delete(id: int):
    with db() as session:
        message = session.get(MessageModel, id)
        if message is None:
            raise EntityNotFoundError()
        session.delete(message)
        session.commit()
