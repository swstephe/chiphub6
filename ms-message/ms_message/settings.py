"""Django settings shared between backend and microservices"""

from shared.settings import *

INSTALLED_APPS.append("ms_message.apps.MessageConfig")

QUEUE_NAME = "message"
