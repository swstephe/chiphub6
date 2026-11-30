"""HTTP routes of the message service.

Uploaded body files are stored here, in the backend; the worker only records their path.
"""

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
    """List messages, optionally filtered by title, sender or recipients."""
    return wait_for(message.message_list(search))


@router.post("/", response=MessageSchema)
def message_create(request, body: MessageCreateSchema, file: File[UploadedFile]):
    """Create a draft from a multipart request: the JSON ``body`` and the body ``file`` to store."""
    with stored("message", file) as path:
        return wait_for(message.message_create(body, path))


@router.get("/{int:id}/", response=MessageSchema)
def message_get(request, id: int):
    """Return one message."""
    return wait_for(message.message_get(id))


@router.get("/{int:id}/content/", response=str)
def message_content(request, id: int):
    """Return the text of a message's body file."""
    return get_store().get_str(wait_for(message.message_get(id)).path)


@router.put("/{int:id}/", response=MessageSchema)
def message_update(request, id: int, body: MessageUpdateSchema, file: File[UploadedFile] = None):
    """Update a message. A new ``file`` replaces the stored one, which is then removed."""
    if file is None:
        return wait_for(message.message_update(id, body))
    old_path = wait_for(message.message_get(id)).path
    with stored("message", file) as path:
        updated = wait_for(message.message_update(id, body, path))
    get_store().delete(old_path)
    return updated


@router.post("/{int:id}/send/", response=str)
def message_send(request, id: int):
    """Send in the background and return the job id; the outcome arrives as a status event."""
    job = message.message_send(id)
    return job.id


@router.delete("/{int:id}/", response={204: None})
def message_delete(request, id: int):
    """Delete a message and its body file."""
    path = wait_for(message.message_delete(id))
    if path:
        get_store().delete(path)
