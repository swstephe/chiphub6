from django.db.models import (
    BigAutoField,
    BooleanField,
    CASCADE,
    CharField,
    DateTimeField,
    ForeignKey,
    IntegerField,
    Model,
)

from api.models import ApiFileModel


class DocModel(Model):
    id = BigAutoField(primary_key=True)
    title = CharField(max_length=255)
    folder = CharField(max_length=255)
    body = ForeignKey(ApiFileModel, on_delete=CASCADE, related_name="doc_body")
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
    version = IntegerField(default=1)


class DocTagModel(Model):
    id = BigAutoField(primary_key=True)
    doc = ForeignKey(DocModel, on_delete=CASCADE, related_name="tags")
    tag = CharField(max_length=255)
