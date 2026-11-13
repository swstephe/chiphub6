from ninja import Query

from api.camel import ApiRouter
from chiphub_shared.contracts import doc
from chiphub_shared.contracts.base import wait_for
from chiphub_shared.schemas.doc import (
    DocCreateSchema,
    DocSchema,
    DocSearchSchema,
    DocUpdateSchema,
)

router = ApiRouter(tags=["doc"])


@router.get("/", response=list[DocSchema])
def doc_list(request, search: Query[DocSearchSchema]):
    return wait_for(doc.doc_list(search))


@router.post("/", response=DocSchema)
def doc_create(request, body: DocCreateSchema):
    return wait_for(doc.doc_create(body))


@router.get("/{int:id}/", response=DocSchema)
def doc_get(request, id: int):
    return wait_for(doc.doc_get(id))


@router.put("/{int:id}/", response=DocSchema)
def doc_update(request, id: int, body: DocUpdateSchema):
    return wait_for(doc.doc_update(id, body))


@router.delete("/{int:id}/", response={204: None})
def doc_delete(request, id: int):
    wait_for(doc.doc_delete(id))
