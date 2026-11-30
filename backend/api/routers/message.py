from ninja import File, Query, Router, UploadedFile

from api.files import stored
from shared.contracts import message
from shared.contracts.base import wait_for
from shared.dependencies import get_store
from shared.schemas.message import (
    MessageCreateSchema,
    MessageSchema,
    MessageSearchSchema,
    MessageUpdateSchema,
)

router = Router(tags=["message"], by_alias=True)


@router.get("/", response=list[MessageSchema])
def message_list(request, search: Query[MessageSearchSchema]):
    return wait_for(message.message_list(search))


@router.post("/", response=MessageSchema)
def message_create(request, body: MessageCreateSchema, file: File[UploadedFile]):
    with stored("message", file) as path:
        return wait_for(message.message_create(body, path))


@router.get("/{int:id}/", response=MessageSchema)
def message_get(request, id: int):
    return wait_for(message.message_get(id))


@router.get("/{int:id}/content/", response=str)
def message_content(request, id: int):
    return get_store().get_str(wait_for(message.message_get(id)).path)


@router.put("/{int:id}/", response=MessageSchema)
def message_update(request, id: int, body: MessageUpdateSchema, file: File[UploadedFile] = None):
    if file is None:
        return wait_for(message.message_update(id, body))
    old_path = wait_for(message.message_get(id)).path
    with stored("message", file) as path:
        updated = wait_for(message.message_update(id, body, path))
    get_store().delete(old_path)
    return updated


@router.post("/{int:id}/send/", response=str)
def message_send(request, id: int):
    job = message.message_send(id)
    return job.id


@router.delete("/{int:id}/", response={204: None})
def message_delete(request, id: int):
    path = wait_for(message.message_delete(id))
    if path:
        get_store().delete(path)
