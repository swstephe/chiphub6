from django.contrib import admin
from .models import (
    MessageModel,
    MessageRecipientModel,
)

admin.site.register(MessageModel)
admin.site.register(MessageRecipientModel)
