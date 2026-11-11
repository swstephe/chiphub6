from django.db.models import (
    CharField,
    IntegerField,
    Model,
    BigAutoField,
)


class ApiFileModel(Model):
    class Meta:
        db_table = "api_file"

    id = BigAutoField(primary_key=True)
    file_id = CharField(max_length=64)
    name = CharField(max_length=64)
    content_type = CharField(max_length=64)
    size = IntegerField()
    sha256 = CharField(max_length=64)
