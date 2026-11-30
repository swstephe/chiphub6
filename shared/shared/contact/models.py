"""Database models of the contact service."""

from django.db.models import (
    BigAutoField,
    CharField,
    DateTimeField,
    Model,
)


class ContactModel(Model):
    """A person with a name and an email address."""

    class Meta:
        db_table = 'contact'

    id = BigAutoField(primary_key=True)
    name = CharField(max_length=255)
    email = CharField(max_length=255, blank=True, null=True)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
