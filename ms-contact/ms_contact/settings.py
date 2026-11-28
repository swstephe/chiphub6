"""Django settings shared between backend and microservices"""

from shared.settings import *

INSTALLED_APPS.append("ms_contact.apps.ContactConfig")

QUEUE_NAME = "contact"
