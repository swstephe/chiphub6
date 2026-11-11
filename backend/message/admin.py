from django.contrib import admin
from .models import (
    MessageModel,
    MessageThreadModel,
)

admin.site.register(MessageModel)
admin.site.register(MessageThreadModel)
