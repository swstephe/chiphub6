from django.apps import apps
from django.conf import settings
from django.contrib import admin


class AllFieldAdmin(admin.ModelAdmin):
    def get_list_display(self, request):
        return [field.name for field in self.model._meta.fields]


for name in settings.SERVICES:
    admin.site.register(apps.get_app_config(name).get_models(), AllFieldAdmin)
