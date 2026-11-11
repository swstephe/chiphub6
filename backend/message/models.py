from django.db.models import (
    BigAutoField,
    BooleanField,
    CASCADE,
    CharField,
    DateTimeField,
    ForeignKey,
    ManyToManyField,
    Model,
    TextChoices,
)

from api.models import ApiFileModel
from contact.models import ContactModel


class MessageThreadModel(Model):
    class Meta:
        db_table = "message_thread"

    id = BigAutoField(primary_key=True)


class MessageModel(Model):
    class Meta:
        db_table = "message"

    class Status(TextChoices):
        SENT = "S", "Sent"
        RECEIVED = "R", "Received"

    id = BigAutoField(primary_key=True)
    thread = CharField(max_length=255)
    status = CharField(max_length=1, choices=Status.choices, default=Status.SENT)
    folder = CharField(max_length=64, default="inbox")
    message_from = ForeignKey(ContactModel, on_delete=CASCADE, related_name="sent_messages")
    recipients_to = ManyToManyField(ContactModel, related_name="to_messages")
    recipients_cc = ManyToManyField(ContactModel, related_name="cc_messages")
    recipients_bcc = ManyToManyField(ContactModel, related_name="bcc_messages")
    body = ForeignKey(ApiFileModel, on_delete=CASCADE)
    attachments = ManyToManyField(ApiFileModel, related_name="message_attachments")
    in_reply_to = ForeignKey("MessageModel", on_delete=CASCADE, null=True, related_name="replies")
    read = BooleanField(default=False)
    sent_at = DateTimeField(null=True)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
