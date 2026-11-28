from django.db import transaction
from django.db.models import Q
from pydantic import validate_call

from shared.contact.models import ContactModel
from shared.schemas.contact import (
    ContactCreateSchema,
    ContactSchema,
    ContactSearchSchema,
    ContactUpdateSchema,
)


@validate_call
@transaction.atomic
def contact_create(body: ContactCreateSchema) -> ContactSchema:
    contact = ContactModel.objects.create(**body.model_dump())
    contact.refresh_from_db()
    return ContactSchema.model_validate(contact)


def contact_get(id: int) -> ContactSchema:
    contact = ContactModel.objects.get(pk=id)
    return ContactSchema.model_validate(contact)


@validate_call
def contact_list(search: ContactSearchSchema) -> list[ContactSchema]:
    query = Q()
    if search.name:
        query |= Q(name__icontains=search.name)
    if search.email:
        query |= Q(email__icontains=search.email)
    return [
        ContactSchema.model_validate(row)
        for row in ContactModel.objects.filter(query).order_by(ContactModel.name)
    ]


@validate_call
@transaction.atomic
def contact_update(id: int, body: ContactUpdateSchema) -> ContactSchema:
    contact = ContactModel.objects.get(pk=id)
    contact_data = body.model_dump(exclude_unset=True)
    for key, value in contact_data.items():
        setattr(contact, key, value)
    contact.save()
    contact.refresh_from_db()
    return ContactSchema.model_validate(contact)


@transaction.atomic
def contact_delete(id: int):
    ContactModel.objects.filter(id=id).delete()
