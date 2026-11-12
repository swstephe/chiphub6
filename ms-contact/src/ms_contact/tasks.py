from pydantic import validate_call
from sqlalchemy import or_
from sqlmodel import col, select

from chiphub_shared.errors import EntityNotFoundError
from chiphub_shared.models.base import db
from chiphub_shared.models.contact import ContactModel
from chiphub_shared.schemas.contact import (
    ContactCreateSchema,
    ContactSchema,
    ContactSearchSchema,
    ContactUpdateSchema,
)


@validate_call
def contact_create(body: ContactCreateSchema) -> ContactSchema:
    contact = ContactModel(**body.model_dump())
    with db() as session:
        session.add(contact)
        session.commit()
        session.refresh(contact)
    return ContactSchema.model_validate(contact)


def contact_get(id: int) -> ContactSchema:
    with db() as session:
        contact = session.get(ContactModel, id)
        if not contact:
            raise EntityNotFoundError()
        return ContactSchema.model_validate(contact)


@validate_call
def contact_list(search: ContactSearchSchema) -> list[ContactSchema]:
    q = select(ContactModel).order_by(ContactModel.name)
    cons = []
    if search.name:
        cons.append(col(ContactModel.name).like(f"%{search.name}%"))
    if search.email:
        cons.append(col(ContactModel.email).like(f"%{search.email}%"))
    if cons:
        q = q.where(or_(*cons))
    with db() as session:
        return [
            ContactSchema.model_validate(contact)
            for contact in session.exec(q).all()
        ]


@validate_call
def contact_update(id: int, body: ContactUpdateSchema) -> ContactSchema:
    contact_data = body.model_dump(exclude_unset=True)
    with db() as session:
        contact = session.get(ContactModel, id)
        if not contact:
            raise EntityNotFoundError()
        for key, value in contact_data.items():
            setattr(contact, key, value)
        session.commit()
        session.refresh(contact)
        return ContactSchema.model_validate(contact)


def contact_delete(id: int):
    with db() as session:
        contact = session.get(ContactModel, id)
        if not contact:
            raise EntityNotFoundError()
        session.delete(contact)
        session.commit()
