from django.contrib import admin
from .models import (
    ContactModel,
    ContactEmailModel,
    ContactNameModel,
    ContactPhoneModel,
    ContactTagModel,
)

admin.site.register(ContactModel)
admin.site.register(ContactEmailModel)
admin.site.register(ContactNameModel)
admin.site.register(ContactPhoneModel)
admin.site.register(ContactTagModel)
