from sqlmodel import col, select

from chiphub_shared.errors import EntityNotFoundError
from chiphub_shared.schemas.doc import (
    DocCreateSchema,
    DocSearchSchema,
    DocUpdateSchema,
)
from chiphub_shared.models.base import db
from chiphub_shared.models.doc import DocModel


def doc_create(body: DocCreateSchema) -> DocModel:
    doc = DocModel(**body.model_dump())
    with db() as session:
        session.add(doc)
        session.commit()
        session.refresh()
    return doc


def doc_get(id: int) -> DocModel:
    with db() as session:
        doc = session.get(DocModel, id)
        if not doc:
            raise EntityNotFoundError()
        return doc


def doc_list(search: DocSearchSchema) -> list[DocModel]:
    q = select(DocModel).order_by(DocModel.title)
    if search.title:
        q = q.where(col(DocModel.title).contains(search.title))
    with db() as session:
        return session.exec(q).all()


def doc_update(id: int, body: DocUpdateSchema) -> DocModel:
    doc_data = body.model_dump(exclude_unset=True)
    with db() as session:
        doc = session.get(DocModel, id)
        if not doc:
            raise EntityNotFoundError()
        for key, value in doc_data.items():
            setattr(doc, key, value)
        session.commit()
        session.refresh()
        return doc


def doc_delete(id: int):
    with db() as session:
        doc = session.get(DocModel, id)
        if not doc:
            raise EntityNotFoundError()
        session.delete(doc)
        session.commit()
