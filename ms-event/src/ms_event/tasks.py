from chiphub_shared.errors import EntityNotFoundError
from sqlalchemy import or_
from sqlmodel import col, select

from chiphub_shared.schemas.event import (
    EventCreateSchema,
    EventRespondSchema,
    EventSearchSchema,
    EventUpdateSchema,
)
from chiphub_shared.models.base import db
from chiphub_shared.models.contact import ContactModel
from chiphub_shared.models.event import (
    EventAttendeeModel,
    EventModel,
)


def event_create(body: EventCreateSchema) -> EventModel:
    event = EventModel(**body.model_dump())
    with db() as session:
        session.add(event)
        session.commit()
        session.refresh(event)
    return event


def event_get(id: int) -> EventModel | None:
    with db() as session:
        return session.get(EventModel, id)


def event_list(search: EventSearchSchema) -> list[EventModel]:
    q = select(EventModel).order_by(col(EventModel.start))
    cond = []
    if search.title:
        cond.append(col(EventModel.title).contains(search.title))
    if search.description:
        cond.append(col(EventModel.description).contains(search.description))
    if len(cond) == 1:
        q = q.where(cond[0])
    elif len(cond) > 1:
        q = q.where(or_(*cond))
    if search.before:
        q = q.where(col(EventModel.start) < search.before)
    if search.after:
        q = q.where(col(EventModel.start) > search.after)
    if search.attendee:
        q = (
            q
            .join(
                EventAttendeeModel,
                col(EventAttendeeModel.event_id) == EventModel.id
            )
            .join(
                ContactModel,
                col(EventAttendeeModel.contact_id) == ContactModel.id
            )
            .where(or_(
                col(ContactModel.email).ilike(f"%{search.attendee}%"),
                col(ContactModel.name).ilike(f"%{search.attendee}%"),
            ))
        )
    with db() as session:
        return session.exec(q).all()


def event_respond(id: int, respond: EventRespondSchema):
    q = select(EventAttendeeModel).where(col(EventModel.id) == id)
    q = (
        q
        .join(
            ContactModel,
            col(EventAttendeeModel.contact_id) == ContactModel.id
        )
        .where(or_(
            col(ContactModel.email).ilike(f"%{respond.attendee}%"),
            col(ContactModel.name).ilike(f"%{respond.attendee}%"),
        ))
    )
    with db() as session:
        attendee = session.exec(q).first()
        if not attendee:
            raise EntityNotFoundError()
        attendee.status = respond.status
        session.commit()
        session.refresh()


def event_update(id: int, body: EventUpdateSchema) -> EventModel:
    event_data = body.model_dump(exclude_unset=True)
    with db() as session:
        event = session.get(EventModel, id)
        if not event:
            raise EntityNotFoundError()
        for key, value in event_data.items():
            setattr(event, key, value)
        session.commit()
        session.refresh()
        return event


def event_delete(id: int):
    with db() as session:
        event = session.get(EventModel, id)
        if not event:
            raise EntityNotFoundError()
        session.delete(event)
        session.commit()
