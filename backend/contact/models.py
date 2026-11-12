from django.db.models import (
    BigAutoField,
    CharField,
    DateTimeField,
    Model,
)


class ContactModel(Model):
    class Meta:
        db_table = 'contact'

    id = BigAutoField(primary_key=True)
    name = CharField(max_length=255)
    email = CharField(max_length=255, blank=True, null=True)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
