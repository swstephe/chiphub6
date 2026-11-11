from django.db.models import (
    BigAutoField,
    BooleanField,
    CASCADE,
    CharField,
    DateTimeField,
    ForeignKey,
    IntegerField,
    ManyToManyField,
    Model,
    TextChoices,
    TextField,
)


class EventModel(Model):
    class Meta:
        db_table = "calendar_event"

    id = BigAutoField(primary_key=True)
    title = CharField(max_length=255)
    start = DateTimeField(null=True)
    end = DateTimeField(null=True)
    all_day = BooleanField(default=False)
    timezone = CharField(max_length=255, null=True)
    location = CharField(max_length=255, null=True)
    description = TextField(null=True)
    recurrence = CharField(max_length=255, null=True)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)


class EventAttendeeModel(Model):
    class Meta:
        db_table = "calendar_event_attendee"

    class Status(TextChoices):
        PENDING = "P", "Pending"
        ACCEPTED = "A", "Accepted"
        DECLINED = "D", "Declined"
        TENTATIVE = "T", "Tentative"

    id = BigAutoField(primary_key=True)
    email = CharField(max_length=255)
    events = ManyToManyField(EventModel, related_name="attendees")
    status = CharField(max_length=1, choices=Status.choices, default=Status.PENDING)


class EventReminderModel(Model):
    class Meta:
        db_table = "calendar_event_reminder"

    id = BigAutoField(primary_key=True)
    event = ForeignKey(EventModel, on_delete=CASCADE, related_name="reminders")
    minutes_before = IntegerField(null=True, default=10)
