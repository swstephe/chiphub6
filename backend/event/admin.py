from django.contrib import admin
from shared.event.models import (
    EventModel,
    EventAttendeeModel,
)

admin.site.register(EventModel)
admin.site.register(EventAttendeeModel)
