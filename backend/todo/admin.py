from django.contrib import admin
from .models import (
    TodoListModel,
    TodoModel,
)

admin.site.register(TodoListModel)
admin.site.register(TodoModel)
