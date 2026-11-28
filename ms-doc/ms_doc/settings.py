"""Django settings shared between backend and microservices"""

from shared.settings import *

INSTALLED_APPS.append("ms_doc.apps.DocConfig")

QUEUE_NAME = "doc"
