from ninja import Query, Router

from shared.contracts import contact
from shared.contracts.base import wait_for
from shared.schemas.contact import (
    ContactCreateSchema,
    ContactSchema,
    ContactSearchSchema,
    ContactUpdateSchema,
)

router = Router(tags=["contact"], by_alias=True)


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


@router.delete("/{int:id}/", response={204: None})
def contact_delete(request, id: int):
    wait_for(contact.contact_delete(id))
