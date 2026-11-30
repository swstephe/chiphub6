"""HTTP routes of the event service. Each calls the contract and waits for the worker's result."""

from ninja import Query, Router

from shared.contracts import event
from shared.contracts.base import wait_for
from shared.schemas.event import (
    EventCreateSchema,
    EventRespondSchema,
    EventSchema,
    EventSearchSchema,
    EventUpdateSchema,
)

router = Router(tags=["event"], by_alias=True)


@router.get("/", response=list[EventSchema])
def event_list(request, search: Query[EventSearchSchema]):
    """List events, optionally filtered by text, date range or attendee."""
    return wait_for(event.event_list(search))


@router.post("/", response=EventSchema)
def event_create(request, body: EventCreateSchema):
    """Create an event."""
    return wait_for(event.event_create(body))


@router.get("/{int:id}/", response=EventSchema)
def event_get(request, id: int):
    """Return one event."""
    return wait_for(event.event_get(id))


@router.post("/{int:id}/", response=EventSchema)
def event_respond(request, id: int, query: Query[EventRespondSchema]):
    """Record an attendee's reply to an event."""
    return wait_for(event.event_respond(id, query))


@router.put("/{int:id}/", response=EventSchema)
def event_update(request, id: int, body: EventUpdateSchema):
    """Replace an event's fields and attendees."""
    return wait_for(event.event_update(id, body))


@router.delete("/{int:id}/", response={204: None})
def event_delete(request, id: int):
    """Delete an event."""
    wait_for(event.event_delete(id))

