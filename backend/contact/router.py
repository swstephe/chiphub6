from ninja import Query

from api.camel import ApiRouter
from chiphub_shared.contracts import contact
from chiphub_shared.contracts.base import wait_for
from chiphub_shared.schemas.contact import (
    ContactCreateSchema,
    ContactSchema,
    ContactSearchSchema,
    ContactUpdateSchema,
)

router = ApiRouter(tags=["contact"])


@router.get("/", response=list[ContactSchema])
def contact_list(request, search: Query[ContactSearchSchema]):
    return wait_for(contact.contact_list(search))


@router.post("/", response=ContactSchema)
def contact_create(request, body: ContactCreateSchema):
    return wait_for(contact.contact_create(body))


@router.get("/{int:id}/", response=ContactSchema)
def contact_get(request, id: int):
    return wait_for(contact.contact_get(id))


@router.put("/{int:id}/", response=ContactSchema)
def contact_update(request, id: int, body: ContactUpdateSchema):
    return wait_for(contact.contact_update(id, body))


@router.delete("/{int:id}/")
def contact_delete(request, id: int):
    wait_for(contact.contact_delete(id))
