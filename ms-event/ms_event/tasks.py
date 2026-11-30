"""Tasks of the event service, run by its worker from the ``event`` RQ queue.

Callers do not import this module: they go through ``shared.contracts.event``.
"""

from django.db import transaction
from django.db.models import Q
from pydantic import validate_call

from shared.contact.models import ContactModel
from shared.event.models import (
    EventAttendeeModel,
    EventModel,
)
from shared.schemas.event import (
    EventCreateSchema,
    EventRespondSchema,
    EventSchema,
    EventSearchSchema,
    EventUpdateSchema,
)


@validate_call
@transaction.atomic
def event_create(body: EventCreateSchema) -> EventSchema:
    """Store a new event. Attendees are matched by email; unknown emails are ignored."""
    data = body.model_dump()
    attendees = data.pop("attendees")
    event = EventModel.objects.create(**data)
    event.attendees.set(ContactModel.objects.filter(email__in=attendees))
    return EventSchema.model_validate(event)


def event_get(id: int) -> EventSchema:
    """Return one event; raises if it does not exist."""
    event = EventModel.objects.get(pk=id)
    return EventSchema.model_validate(event)


@validate_call
def event_list(search: EventSearchSchema) -> list[EventSchema]:
    """Return the events that pass every given filter, ordered by start."""
    or_query = Q()
    if search.title:
        or_query |= Q(title__icontains=search.title)
    if search.description:
        or_query |= Q(description__icontains=search.description)

    query = Q()
    if or_query:
        query &= or_query

    if search.before:
        query &= Q(start__lt=search.before)
    if search.after:
        query &= Q(start__gt=search.after)

    if search.attendee:
        query &= (
            Q(attendees__email__icontains=search.attendee)
            | Q(attendees__name__icontains=search.attendee)
        )
    return [
        EventSchema.model_validate(row)
        for row in
        EventModel.objects.filter(query)
        .prefetch_related("attendees")
        .distinct()
        .order_by("start")
    ]


@validate_call
@transaction.atomic
def event_respond(id: int, respond: EventRespondSchema):
    """Record the reply of an attendee, who is found by email or name."""
    attendee = EventAttendeeModel.objects.get(
        Q(contact__email__icontains=respond.attendee)
        | Q(contact__name__icontains=respond.attendee),
        event_id=id,
    )
    attendee.status = EventAttendeeModel.Status[respond.status.name]
    attendee.save()
    return EventSchema.model_validate(attendee.event)


@validate_call
@transaction.atomic
def event_update(id: int, body: EventUpdateSchema) -> EventSchema:
    """Overwrite an event's fields and replace its attendees."""
    event = EventModel.objects.get(id=id)
    event_data = body.model_dump(exclude_unset=True)
    attendees = event_data.pop("attendees", None)
    for key, value in event_data.items():
        setattr(event, key, value)
    event.save()
    if attendees is not None:
        event.attendees.set(ContactModel.objects.filter(email__in=attendees))
    return EventSchema.model_validate(event)


def event_delete(id: int):
    """Delete an event, if it exists."""
    EventModel.objects.filter(id=id).delete()
