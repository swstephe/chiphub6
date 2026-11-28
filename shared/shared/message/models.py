from django.db.models import (
    BigAutoField,
    BooleanField,
    CASCADE,
    CharField,
    DateTimeField,
    ForeignKey,
    Model,
    TextChoices,
    UniqueConstraint,
)

from shared.contact.models import ContactModel


class MessageModel(Model):
    class Meta:
        db_table = "message"

    id = BigAutoField(primary_key=True)
    title = CharField(max_length=255)
    path = CharField(max_length=255)
    sender = ForeignKey(ContactModel, on_delete=CASCADE, related_name="sent_messages")
    sent = BooleanField(default=False)
    sent_at = DateTimeField(null=True)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)


class MessageRecipientModel(Model):
    class Meta:
        db_table = "message_recipient"
        constraints = [
            UniqueConstraint(fields=["message", "contact"], name="unique_message_recipient")
        ]

    class Kind(TextChoices):
        TO = "to", "To"
        CC = "cc", "Cc"
        BCC = "bcc", "Bcc"

    message = ForeignKey(MessageModel, on_delete=CASCADE, related_name="recipients")
    contact = ForeignKey(ContactModel, on_delete=CASCADE)
    kind = CharField(max_length=3, choices=Kind.choices)
