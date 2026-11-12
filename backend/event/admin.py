from django.contrib import admin
from .models import (
    EventModel,
    EventAttendeeModel,
)

admin.site.register(EventModel)
admin.site.register(EventAttendeeModel)
