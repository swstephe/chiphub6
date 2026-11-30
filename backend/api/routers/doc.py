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
    return wait_for(doc.doc_list(search))


@router.post("/", response=DocSchema)
def doc_create(request, body: DocCreateSchema, file: File[UploadedFile]):
    with stored("doc", file) as path:
        return wait_for(doc.doc_create(body, path))


@router.get("/{int:id}/", response=DocSchema)
def doc_get(request, id: int):
    return wait_for(doc.doc_get(id))


@router.get("/{int:id}/content/", response=str)
def doc_content(request, id: int):
    return get_store().get_str(wait_for(doc.doc_get(id)).path)


@router.put("/{int:id}/", response=DocSchema)
def doc_update(request, id: int, body: DocUpdateSchema, file: File[UploadedFile] = None):
    if file is None:
        return wait_for(doc.doc_update(id, body))
    old_path = wait_for(doc.doc_get(id)).path
    with stored("doc", file) as path:
        updated = wait_for(doc.doc_update(id, body, path))
    get_store().delete(old_path)
    return updated


@router.delete("/{int:id}/", response={204: None})
def doc_delete(request, id: int):
    path = wait_for(doc.doc_delete(id))
    if path:
        get_store().delete(path)
