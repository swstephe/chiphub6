"""Django settings shared between backend and microservices"""

from shared.settings import *

INSTALLED_APPS.append("ms_event.apps.EventConfig")

QUEUE_NAME = "event"
