from ninja import Query, Router

from chiphub_shared.contracts import doc
from chiphub_shared.contracts.base import wait_for
from chiphub_shared.schemas.doc import (
    DocCreateSchema,
    DocListSchema,
    DocSchema,
    DocUpdateSchema,
)


router = Router(tags=["doc"])


@router.get("/", response=list[DocSchema])
def doc_list(request, query: Query[DocListSchema]):
    return wait_for(doc.doc_list(query))


@router.post("/", response=DocSchema)
def doc_create(request, body: DocCreateSchema):
    return wait_for(doc.doc_create(body))


@router.get("/{int:id}", response=DocSchema)
def doc_get(request, id: int):
    return wait_for(doc.doc_get(id))


@router.put("/{int:id}", response=DocSchema)
def doc_update(request, id: int, body: DocUpdateSchema):
    return wait_for(doc.doc_update(id, body))


@router.get("/{int:id}/versions", response=list[DocSchema])
def doc_versions(request, id: int, limit: int | None = None):
    return wait_for(doc.doc_versions(id, limit))


@router.delete("/{int:id}", response={204: None})
def doc_delete(request, id: int):
    wait_for(doc.doc_delete(id))
