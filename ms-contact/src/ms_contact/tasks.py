from sqlalchemy import or_
from sqlmodel import col, select

from chiphub_shared.errors import EntityNotFoundError
from chiphub_shared.schemas.contact import (
    ContactCreateSchema,
    ContactSearchSchema,
    ContactUpdateSchema,
)
from chiphub_shared.models.base import db
from chiphub_shared.models.contact import ContactModel


def contact_create(body: ContactCreateSchema) -> ContactModel:
    contact = ContactModel(**body.model_dump())
    with db() as session:
        session.add(contact)
        session.commit()
        session.refresh()
    return contact


def contact_get(id: int) -> ContactModel:
    with db() as session:
        contact = session.get(ContactModel, id)
        if not contact:
            raise EntityNotFoundError()
        return contact


def contact_list(search: ContactSearchSchema) -> list[ContactModel]:
    q = select(ContactModel).order_by(ContactModel.name)
    cons = []
    if search.name:
        cons.append(col(ContactModel.name).like(f"%{search.name}%"))
    if search.email:
        cons.append(col(ContactModel.email).like(f"%{search.email}%"))
    if cons:
        q = q.where(or_(*cons))
    with db() as session:
        return session.exec(q).all()


def contact_update(id: int, body: ContactUpdateSchema) -> ContactModel:
    contact_data = body.model_dump(exclude_unset=True)
    with db() as session:
        contact = session.get(ContactModel, id)
        if not contact:
            raise EntityNotFoundError()
        for key, value in contact_data.items():
            setattr(contact, key, value)
        session.commit()
        session.refresh()
        return contact


def contact_delete(id: int):
    with db() as session:
        contact = session.get(ContactModel, id)
        if not contact:
            raise EntityNotFoundError()
        session.delete(contact)
        session.commit()
