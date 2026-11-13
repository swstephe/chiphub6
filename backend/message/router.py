from ninja import Query

from api.camel import ApiRouter
from chiphub_shared.contracts import message
from chiphub_shared.contracts.base import wait_for
from chiphub_shared.schemas.message import (
    MessageCreateSchema,
    MessageSchema,
    MessageSearchSchema,
    MessageUpdateSchema,
)

router = ApiRouter(tags=["message"])


@router.get("/", response=list[MessageSchema])
def message_list(request, search: Query[MessageSearchSchema]):
    return wait_for(message.message_list(search))


@router.post("/", response=MessageSchema)
def message_create(request, body: MessageCreateSchema):
    return wait_for(message.message_draft(body))


@router.get("/{int:id}/", response=MessageSchema)
def message_get(request, id: int):
    return wait_for(message.message_get(id))


@router.put("/{int:id}/", response=MessageSchema)
def message_update(request, id: int, body: MessageUpdateSchema):
    return wait_for(message.message_update(id, body))


@router.post("/{int:id}/send/", response=str)
def message_send(request, id: int):
    job = message.message_send(id)
    return job.id


@router.delete("/{int:id}/", response={204: None})
def message_delete(request, id: int):
    wait_for(message.message_delete(id))
