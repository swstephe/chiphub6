from ninja import Query, Router

from chiphub_shared.contracts import contact
from chiphub_shared.contracts.base import wait_for
from chiphub_shared.schemas.contact import (
    ContactCreateSchema,
    ContactListSchema,
    ContactSchema,
    ContactSearchSchema,
    ContactUpdateSchema,
)

router = Router(tags=["contact"])


@router.get("/", response=list[ContactSchema])
def contact_list(request, query: Query[ContactListSchema]):
    return wait_for(contact.contact_list(query))


@router.get("/search", response=list[ContactSchema])
def contact_search(request, query: Query[ContactSearchSchema]):
    return wait_for(contact.contact_search(id))


@router.post("/", response=ContactSchema)
def contact_create(request, item: ContactCreateSchema):
    return wait_for(contact.contact_create(item))


@router.get("/{int:id}", response=ContactSchema)
def contact_get(request, id: int):
    return wait_for(contact.contact_get(id))


@router.put("/{int:id}", response=ContactSchema)
def contact_update(request, id: int, item: ContactUpdateSchema):
    return wait_for(contact.contact_update(id, item))


@router.delete("/{int:id}")
def contact_delete(request, id: int):
    wait_for(contact.contact_delete(id))
