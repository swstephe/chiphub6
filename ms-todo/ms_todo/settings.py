"""Django settings shared between backend and microservices"""

from shared.settings import *

INSTALLED_APPS.append("ms_todo.apps.ToDoConfig")

QUEUE_NAME = "todo"
