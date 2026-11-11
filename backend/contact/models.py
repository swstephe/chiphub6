from django.db.models import (
    BigAutoField,
    CASCADE,
    CharField,
    DateTimeField,
    ForeignKey,
    Model,
    OneToOneField,
    TextField,
)


class ContactModel(Model):
    class Meta:
        db_table = 'contact'

    id = BigAutoField(primary_key=True)
    company = CharField(max_length=255, blank=True, null=True)
    notes = TextField(blank=True, null=True)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)


class ContactEmailModel(Model):
    class Meta:
        db_table = 'contact_email'

    id = BigAutoField(primary_key=True)
    contact = ForeignKey(ContactModel, on_delete=CASCADE, related_name='emails')
    address = CharField(max_length=255)
    label = CharField(max_length=64, blank=True, null=True)


class ContactNameModel(Model):
    class Meta:
        db_table = 'contact_name'

    id = BigAutoField(primary_key=True)
    contact = OneToOneField(ContactModel, on_delete=CASCADE, related_name='name')
    given = CharField(max_length=255, blank=True, null=True)
    family = CharField(max_length=255, blank=True, null=True)


class ContactPhoneModel(Model):
    class Meta:
        db_table = 'contact_phone'

    id = BigAutoField(primary_key=True)
    contact = ForeignKey(ContactModel, on_delete=CASCADE, related_name='phones')
    number = CharField(max_length=255, blank=True, null=True)
    label = CharField(max_length=64, blank=True, null=True)


class ContactTagModel(Model):
    class Meta:
        db_table = 'contact_tag'

    id = BigAutoField(primary_key=True)
    contact = ForeignKey(ContactModel, on_delete=CASCADE, related_name='tags')
    tag = CharField(max_length=64, blank=True, null=True)
