"""Registers the models of every service with the Django admin."""

from django.apps import apps
from django.conf import settings
from django.contrib import admin


class AllFieldAdmin(admin.ModelAdmin):
    """Admin list that shows every field of the model as a column."""

    def get_list_display(self, request):
        """Return the names of all the model's fields."""
        return [field.name for field in self.model._meta.fields]


for name in settings.SERVICES:
    admin.site.register(apps.get_app_config(name).get_models(), AllFieldAdmin)
