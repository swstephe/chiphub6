from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from pydantic import validate_call

from shared.message.models import MessageModel
from shared.schemas.message import (
    MessageCreateSchema,
    MessageSchema,
    MessageSearchSchema,
    MessageUpdateSchema,
)


@validate_call
@transaction.atomic
def message_create(body: MessageCreateSchema) -> MessageSchema:
    message = MessageModel.objects.create(**body.model_dump())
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
        query &= recipient_match & Q(recipients__kind__ne="BCC")
    return [
        MessageSchema.model_validate(row)
        for row in MessageModel.objects.filter(query).order_by("-created_at")
    ]


@validate_call
@transaction.atomic
def message_send(id: int) -> MessageSchema:
    message = MessageModel.objects.get(pk=id)
    message.sent = True
    message.sent_at = timezone.now()
    message.save()
    message.refresh_from_db()
    return MessageSchema.model_validate(message)


@validate_call
@transaction.atomic
def message_update(id: int, body: MessageUpdateSchema) -> MessageSchema:
    message = MessageModel.objects.get(pk=id)
    message_data = body.model_dump(exclude_unset=True)
    for key, value in message_data:
        setattr(message, key, value)
    message.save()
    message.refresh_from_db()
    return MessageSchema.model_validate(message)


@transaction.atomic
def message_delete(id: int):
    MessageModel.objects.filter(id=id).delete()
