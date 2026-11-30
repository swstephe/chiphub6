"""Database models of the todo service."""

from django.db.models import (
    BigAutoField,
    BooleanField,
    CharField,
    DateTimeField,
    Model,
)


class ItemModel(Model):
    """A todo item."""

    class Meta:
        db_table = "item"

    id = BigAutoField(primary_key=True)
    item = CharField(max_length=255, null=True, blank=True)
    done = BooleanField(default=False)
    completed_at = DateTimeField(blank=True, null=True)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
