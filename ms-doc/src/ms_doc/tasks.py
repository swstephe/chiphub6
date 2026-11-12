from pydantic import validate_call
from sqlmodel import col, select

from chiphub_shared.errors import EntityNotFoundError
from chiphub_shared.models.base import db
from chiphub_shared.models.doc import DocModel
from chiphub_shared.schemas.doc import (
    DocCreateSchema,
    DocSchema,
    DocSearchSchema,
    DocUpdateSchema,
)


@validate_call
def doc_create(body: DocCreateSchema) -> DocSchema:
    doc = DocModel(**body.model_dump())
    with db() as session:
        session.add(doc)
        session.commit()
        session.refresh(doc)
    return DocSchema.model_validate(doc)


def doc_get(id: int) -> DocSchema:
    with db() as session:
        doc = session.get(DocModel, id)
        if not doc:
            raise EntityNotFoundError()
        return DocSchema.model_validate(doc)


@validate_call
def doc_list(search: DocSearchSchema) -> list[DocSchema]:
    q = select(DocModel).order_by(DocModel.title)
    if search.title:
        q = q.where(col(DocModel.title).contains(search.title))
    with db() as session:
        return [
            DocSchema.model_validate(doc)
            for doc in session.exec(q).all()
        ]


@validate_call
def doc_update(id: int, body: DocUpdateSchema) -> DocSchema:
    doc_data = body.model_dump(exclude_unset=True)
    with db() as session:
        doc = session.get(DocModel, id)
        if not doc:
            raise EntityNotFoundError()
        for key, value in doc_data.items():
            setattr(doc, key, value)
        session.commit()
        session.refresh(doc)
        return DocSchema.model_validate(doc)


def doc_delete(id: int):
    with db() as session:
        doc = session.get(DocModel, id)
        if not doc:
            raise EntityNotFoundError()
        session.delete(doc)
        session.commit()
