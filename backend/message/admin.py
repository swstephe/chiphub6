from django.contrib import admin
from shared.message.models import (
    MessageModel,
    MessageRecipientModel,
)

admin.site.register(MessageModel)
admin.site.register(MessageRecipientModel)
