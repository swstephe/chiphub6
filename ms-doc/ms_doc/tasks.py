"""Tasks of the doc service, run by its worker from the ``doc`` RQ queue.

Callers do not import this module: they go through ``shared.contracts.doc``.
"""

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
def doc_create(body: DocCreateSchema, path: str) -> DocSchema:
    """Store a new doc whose file is at ``path``."""
    doc = DocModel.objects.create(**body.model_dump(), path=path)
    doc.refresh_from_db()
    return DocSchema.model_validate(doc)


def doc_get(id: int) -> DocSchema:
    """Return one doc; raises if it does not exist."""
    doc = DocModel.objects.get(pk=id)
    return DocSchema.model_validate(doc)


@validate_call
def doc_list(search: DocSearchSchema) -> list[DocSchema]:
    """Return the docs whose title contains the search text, ordered by title."""
    query = Q()
    if search.title:
        query |= Q(title__icontains=search.title)
    return [
        DocSchema.model_validate(row)
        for row in DocModel.objects.filter(query).order_by("title")
    ]


@validate_call
@transaction.atomic
def doc_update(id: int, body: DocUpdateSchema, path: str | None = None) -> DocSchema:
    """Overwrite a doc's title, and its file path if ``path`` is given."""
    doc = DocModel.objects.get(pk=id)
    if path:
        doc.path = path
    doc_data = body.model_dump(exclude_unset=True)
    for key, value in doc_data.items():
        setattr(doc, key, value)
    doc.save()
    doc.refresh_from_db()
    return DocSchema.model_validate(doc)


@transaction.atomic
def doc_delete(id: int) -> str | None:
    """Returns the path of the deleted doc's file, for the caller to remove."""
    doc = DocModel.objects.filter(id=id).first()
    if doc:
        doc.delete()
        return doc.path
