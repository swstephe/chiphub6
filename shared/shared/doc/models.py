"""Database models of the doc service."""

from django.db.models import (
    BigAutoField,
    CharField,
    DateTimeField,
    Model,
)



class DocModel(Model):
    """A document: a title and the object-store path of its file."""

    id = BigAutoField(primary_key=True)
    title = CharField(max_length=255)
    path = CharField(max_length=255)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
