from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from pydantic import validate_call

from shared.contact.models import ContactModel
from shared.message.models import MessageModel, MessageRecipientModel
from shared.schemas.message import (
    MessageCreateSchema,
    MessageSchema,
    MessageSearchSchema,
    MessageUpdateSchema,
)


def add_recipient(message: MessageModel, recipient: str, kind: str):
    recipient = ContactModel.objects.filter(
        Q(email__iexact=recipient)
        | Q(name__icontains=recipient)
    ).first()
    if recipient:
        MessageRecipientModel.objects.create(
            message=message,
            contact=recipient,
            kind=kind
        )


@validate_call
@transaction.atomic
def message_create(body: MessageCreateSchema, path: str) -> MessageSchema:
    sender = ContactModel.objects.get(pk=body.sender)
    message = MessageModel.objects.create(
        title=body.title,
        path=path,
        sender=sender,
        created_at=timezone.now(),
    )
    for recipient in body.recipients_to:
        add_recipient(message, recipient, MessageRecipientModel.Kind.TO.value)
    for recipient in body.recipients_cc:
        add_recipient(message, recipient, MessageRecipientModel.Kind.CC.value)
    for recipient in body.recipients_bcc:
        add_recipient(message, recipient, MessageRecipientModel.Kind.BCC.value)
    message.refresh_from_db()
    return MessageSchema.model_validate(message)


@validate_call
def message_get(id: int) -> MessageSchema:
    message = MessageModel.objects.get(pk=id)
    return MessageSchema.model_validate(message)


@validate_call
def message_list(search: MessageSearchSchema) -> list[MessageSchema]:
    query = Q()

    if search.title:
        query &= Q(title__icontains=search.title)

    if search.sender:
        query &= (
            Q(sender__name__icontains=search.sender)
            | Q(sender__email__icontains=search.sender)
        )

    if search.recipients:
        recipient_match = Q()
        for recipient in search.recipients:
            recipient_match |= (
                Q(recipients__contact__name__icontains=recipient)
                | Q(recipients__contact__email__icontains=recipient)
            )
        visible = [MessageRecipientModel.Kind.TO, MessageRecipientModel.Kind.CC]
        query &= recipient_match & Q(recipients__kind__in=visible)
    return [
        MessageSchema.model_validate(row)
        for row in MessageModel.objects.filter(query).distinct().order_by("-created_at")
    ]


@validate_call
@transaction.atomic
def message_send(id: int) -> MessageSchema:
    message = MessageModel.objects.get(pk=id)
    message.sent = True
    message.sent_at = timezone.now()
    message.save()
    return MessageSchema.model_validate(message)


@validate_call
@transaction.atomic
def message_update(id: int, body: MessageUpdateSchema, path: str | None = None) -> MessageSchema:
    message = MessageModel.objects.get(pk=id)
    message.title = body.title
    if path:
        message.path = path
    message.sender_id = body.sender.id
    message.save()
    message.recipients.all().delete()
    MessageRecipientModel.objects.bulk_create(
        MessageRecipientModel(message=message, contact_id=contact.id, kind=kind)
        for kind, contacts in (
            (MessageRecipientModel.Kind.TO, body.recipients_to),
            (MessageRecipientModel.Kind.CC, body.recipients_cc),
            (MessageRecipientModel.Kind.BCC, body.recipients_bcc),
        )
        for contact in contacts
    )
    return MessageSchema.model_validate(message)


@transaction.atomic
def message_delete(id: int) -> str | None:
    """Returns the path of the deleted message's file, for the caller to remove."""
    message = MessageModel.objects.filter(id=id).first()
    if message:
        message.delete()
        return message.path
