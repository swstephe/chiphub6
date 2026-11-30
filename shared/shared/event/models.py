"""Database models of the event service."""

from django.db.models import (
    BigAutoField,
    CASCADE,
    CharField,
    DateTimeField,
    ForeignKey,
    ManyToManyField,
    Model,
    TextChoices,
    UniqueConstraint,
)

from shared.contact.models import ContactModel


class EventModel(Model):
    """A calendar event attended by contacts."""

    class Meta:
        db_table = "event"

    id = BigAutoField(primary_key=True)
    title = CharField(max_length=255)
    description = CharField(max_length=255, null=True, blank=True)
    start = DateTimeField(null=True)
    end = DateTimeField(null=True)
    attendees = ManyToManyField(ContactModel, through="EventAttendeeModel", related_name="events")
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)


class EventAttendeeModel(Model):
    """One attendee of an event, with their reply."""

    class Meta:
        db_table = "event_attendee"
        constraints = [
            UniqueConstraint(fields=["event", "contact"], name="unique_event_contact")
        ]

    class Status(TextChoices):
        """The reply codes stored in ``status``."""

        PENDING = "P", "Pending"
        ACCEPTED = "A", "Accepted"
        DECLINED = "D", "Declined"
        TENTATIVE = "T", "Tentative"

    event = ForeignKey(EventModel, on_delete=CASCADE)
    contact = ForeignKey(ContactModel, on_delete=CASCADE)
    status = CharField(max_length=1, choices=Status.choices, default=Status.PENDING)
