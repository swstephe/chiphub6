"""HTTP routes of the doc service.

Uploaded files are stored here, in the backend; the worker only records their path.
"""

from ninja import File, Query, Router, UploadedFile

from api.files import stored
from shared.contracts import doc
from shared.contracts.base import wait_for
from shared.dependencies import get_store
from shared.schemas.doc import (
    DocCreateSchema,
    DocSchema,
    DocSearchSchema,
    DocUpdateSchema,
)

router = Router(tags=["doc"], by_alias=True)


@router.get("/", response=list[DocSchema])
def doc_list(request, search: Query[DocSearchSchema]):
    """List docs, optionally only those matching a title."""
    return wait_for(doc.doc_list(search))


@router.post("/", response=DocSchema)
def doc_create(request, body: DocCreateSchema, file: File[UploadedFile]):
    """Create a doc from a multipart request: the JSON ``body`` and the ``file`` to store."""
    with stored("doc", file) as path:
        return wait_for(doc.doc_create(body, path))


@router.get("/{int:id}/", response=DocSchema)
def doc_get(request, id: int):
    """Return one doc."""
    return wait_for(doc.doc_get(id))


@router.get("/{int:id}/content/", response=str)
def doc_content(request, id: int):
    """Return the text of a doc's file."""
    return get_store().get_str(wait_for(doc.doc_get(id)).path)


@router.put("/{int:id}/", response=DocSchema)
def doc_update(request, id: int, body: DocUpdateSchema, file: File[UploadedFile] = None):
    """Update a doc. A new ``file`` replaces the stored one, which is then removed."""
    if file is None:
        return wait_for(doc.doc_update(id, body))
    old_path = wait_for(doc.doc_get(id)).path
    with stored("doc", file) as path:
        updated = wait_for(doc.doc_update(id, body, path))
    get_store().delete(old_path)
    return updated


@router.delete("/{int:id}/", response={204: None})
def doc_delete(request, id: int):
    """Delete a doc and its file."""
    path = wait_for(doc.doc_delete(id))
    if path:
        get_store().delete(path)
