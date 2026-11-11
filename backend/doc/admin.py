from django.contrib import admin
from .models import (
    DocModel,
    DocTagModel,
)

admin.site.register(DocModel)
admin.site.register(DocTagModel)
