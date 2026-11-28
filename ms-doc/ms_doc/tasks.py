from django.db import transaction
from django.db.models import Q
from pydantic import validate_call

from shared.doc.models import DocModel
from shared.schemas.doc import (
    DocCreateSchema,
    DocSchema,
    DocSearchSchema,
    DocUpdateSchema,
)


@validate_call
@transaction.atomic
def doc_create(body: DocCreateSchema) -> DocSchema:
    doc = DocModel.objects.create(**body.model_dump())
    doc.refresh_from_db()
    return DocSchema.model_validate(doc)


def doc_get(id: int) -> DocSchema:
    doc = DocModel.objects.get(pk=id)
    return DocSchema.model_validate(doc)


@validate_call
def doc_list(search: DocSearchSchema) -> list[DocSchema]:
    query = Q()
    if search.title:
        query |= Q(title__icontains=search.title)
    return [
        DocSchema.model_validate(row)
        for row in DocModel.objects.filter(query).order_by(DocModel.title)
    ]


@validate_call
@transaction.atomic
def doc_update(id: int, body: DocUpdateSchema) -> DocSchema:
    doc = DocModel.objects.get(pk=id)
    doc_data = body.model_dump(exclude_unset=True)
    for key, value in doc_data.items():
        setattr(doc, key, value)
    doc.save()
    doc.refresh_from_db()
    return DocSchema.model_validate(doc)


@transaction.atomic
def doc_delete(id: int):
    DocModel.objects.filter(id=id).delete()
