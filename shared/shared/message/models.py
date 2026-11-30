"""Database models of the message service."""

from django.db.models import (
    CASCADE,
    BigAutoField,
    BooleanField,
    CharField,
    DateTimeField,
    ForeignKey,
    Model,
    TextChoices,
    UniqueConstraint,
)

from shared.contact.models import ContactModel


class MessageModel(Model):
    """A message from one contact to others. Its body is a file in the object store."""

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

    def contacts(self, kind: str) -> list[ContactModel]:
        """The contacts who receive this message as ``kind``: "to", "cc" or "bcc"."""
        return [row.contact for row in self.recipients.all() if row.kind == kind]

    @property
    def recipients_to(self) -> list[ContactModel]:
        """The contacts on the To line."""
        return self.contacts("to")

    @property
    def recipients_cc(self) -> list[ContactModel]:
        """The contacts on the Cc line."""
        return self.contacts("cc")

    @property
    def recipients_bcc(self) -> list[ContactModel]:
        """The contacts on the Bcc line."""
        return self.contacts("bcc")


class MessageRecipientModel(Model):
    """One recipient of a message."""

    class Meta:
        db_table = "message_recipient"
        constraints = [  # noqa: RUF012
            UniqueConstraint(fields=["message", "contact"], name="unique_message_recipient")
        ]

    class Kind(TextChoices):
        """Which line of the message a recipient is on."""

        TO = "to", "To"
        CC = "cc", "Cc"
        BCC = "bcc", "Bcc"

    message = ForeignKey(MessageModel, on_delete=CASCADE, related_name="recipients")
    contact = ForeignKey(ContactModel, on_delete=CASCADE)
    kind = CharField(max_length=3, choices=Kind.choices)
