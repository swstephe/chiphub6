"""Django settings shared between backend and microservices"""

from pathlib import Path

import environ


THIS_DIR = Path(__file__).resolve().parent
BASE_DIR = THIS_DIR.parent.parent
ENV_FILE = BASE_DIR / ".env"

env = environ.Env()
environ.Env.read_env(ENV_FILE)

DEBUG = env.bool("DJANGO_DEBUG", False)
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
SECRET_KEY = env.str("DJANGO_SECRET_KEY", "worker-only-secret")
TIME_ZONE = env.str("DJANGO_TIME_ZONE", "UTC")

LANGUAGE_CODE = env.str("DJANGO_LANGUAGE_CODE", "en-us")
USE_I18N = env.bool("USE_I18N", False)
USE_TZ = env.bool("USE_TZ", True)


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
    "default": DATABASE_URL,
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

SERVICES = ["contact", "doc", "event", "message", "todo"]

RQ_QUEUES = {
    name: {
        "URL": REDIS_URL,
        "DEFAULT_TIMEOUT": RQ_DEFAULT_TIMEOUT,
        "DEFAULT_RESULT_TTL": RQ_DEFAULT_RESULT_TTL,
    }
    for name in ["default", *SERVICES]
}

INSTALLED_APPS = ["django_rq", *(f"shared.{name}" for name in SERVICES)]

STORE_ADAPTER = env.str("STORE_ADAPTER", "shared.adapters.store.seaweed.SeaweedAdapter")
SEAWEED_BUCKET_NAME = env.str("SEAWEED_BUCKET_NAME", "chiphub")
SEAWEED_SCHEME = env.str("SEAWEED_SCHEME", "http")
SEAWEED_HOST = env.str("SEAWEED_HOST", "seaweedfs")
SEAWEED_PORT = env.int("SEAWEED_PORT", 8333)
SEAWEED_ENDPOINT = env.str("SEAWEED_ENDPOINT", f"{SEAWEED_SCHEME}://{SEAWEED_HOST}:{SEAWEED_PORT}")
AWS_ACCESS_KEY_ID = env.str("AWS_ACCESS_KEY_ID", "any")
AWS_SECRET_ACCESS_KEY = env.str("AWS_SECRET_ACCESS_KEY", "any")

