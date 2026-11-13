from ninja import Query

from api.camel import ApiRouter
from chiphub_shared.contracts import event
from chiphub_shared.contracts.base import wait_for
from chiphub_shared.schemas.event import (
    EventCreateSchema,
    EventRespondSchema,
    EventSchema,
    EventSearchSchema,
    EventUpdateSchema,
)

router = ApiRouter(tags=["event"])


@router.get("/", response=list[EventSchema])
def event_list(request, search: Query[EventSearchSchema]):
    return wait_for(event.event_list(search))


@router.post("/", response=EventSchema)
def event_create(request, body: EventCreateSchema):
    return wait_for(event.event_create(body))


@router.get("/{int:id}/", response=EventSchema)
def event_get(request, id: int):
    return wait_for(event.event_get(id))


@router.post("/{int:id}/", response=EventSchema)
def event_respond(request, id: int, query: Query[EventRespondSchema]):
    return wait_for(event.event_respond(id, query))


@router.put("/{int:id}/", response=EventSchema)
def event_update(request, id: int, body: EventUpdateSchema):
    return wait_for(event.event_update(id, body))


@router.delete("/{int:id}/", response={204: None})
def event_delete(request, id: int):
    wait_for(event.event_delete(id))
