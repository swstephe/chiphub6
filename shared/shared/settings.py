"""Django settings shared between backend and microservices"""

from pathlib import Path

import environ


THIS_DIR = Path(__file__).resolve().parent
BASE_DIR = THIS_DIR.parent.parent
ENV_FILE = BASE_DIR / ".env"
IN_DOCKER = Path("/.dockerenv").exists()

env = environ.Env()
environ.Env.read_env(ENV_FILE)

DEBUG = env.bool("DJANGO_DEBUG", False)
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
SECRET_KEY = env.str("DJANGO_SECRET_KEY", "worker-only-secret")
TIME_ZONE = env.str("DJANGO_TIME_ZONE", "UTC")

LANGUAGE_CODE = env.str("DJANGO_LANGUAGE_CODE", "en-us")
USE_I18N = env.bool("USE_I18N", False)
USE_TZ = env.bool("USE_TZ", True)
USE_L10N = env.bool("USE_L10N", False)


# Shared Database settings
DB_USERNAME = env.str("DB_USERNAME", "chiphub")
DB_PASSWORD = env.str("DB_PASSWORD")
DB_HOST = env.str("DB_HOST", "postgres")
DB_PORT = env.int("DB_PORT", 5432)
DB_NAME = env.str("DB_NAME", "chiphub")
DATABASE_URL = env.db(
    default=f"postgres://{DB_USERNAME}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

DATABASES = {
    "default": {**DATABASE_URL, "DISABLE_SERVER_SIDE_CURSORS": True}
}

# Shared REDIS settings
REDIS_HOST = env.str("REDIS_HOST", "redis")
REDIS_PORT = env.int("REDIS_PORT", 6379)
REDIS_DB = env.str("REDIS_DB", "0")
REDIS_URL = env.str("REDIS_URL", f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}")

RQ_DEFAULT_TIMEOUT = env.int("RQ_DEFAULT_TIMEOUT", 360)
RQ_DEFAULT_RESULT_TTL = env.int("RQ_DEFAULT_RESULT_TTL", 600)
RQ_QUEUE_BASE = {
    "HOST": REDIS_HOST,
    "PORT": REDIS_PORT,
    "DB": REDIS_DB,
    "DEFAULT_RESULT_TTL": RQ_DEFAULT_RESULT_TTL,
    "DEFAULT_TIMEOUT": RQ_DEFAULT_TIMEOUT,
}
RQ_QUEUES = {
    "default": RQ_QUEUE_BASE,
    "contact": RQ_QUEUE_BASE,
    "doc": RQ_QUEUE_BASE,
    "event": RQ_QUEUE_BASE,
    "message": RQ_QUEUE_BASE,
    "todo": RQ_QUEUE_BASE,
}

INSTALLED_APPS = [
    "django.contrib.postgres",
    "django_rq",
    "shared.contact",
    "shared.doc",
    "shared.event",
    "shared.message",
    "shared.todo",
]
