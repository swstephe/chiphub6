from django.contrib import admin
from .models import (
    EventModel,
    EventAttendeeModel,
    EventReminderModel,
)

admin.site.register(EventModel)
admin.site.register(EventAttendeeModel)
admin.site.register(EventReminderModel)
