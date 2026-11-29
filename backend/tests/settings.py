"""Settings for the test suite: no Postgres, Redis, SeaweedFS or worker containers needed."""
import os

# backend.settings refuses to load without these; the values are never used.
os.environ.setdefault("DB_PASSWORD", "unused")
os.environ.setdefault("DJANGO_SECRET_KEY", "test-only")

from backend.settings import *  # noqa: E402, F403

DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}

# Run each job inside enqueue(), in this process, instead of handing it to a worker.
RQ_QUEUES = {name: {**config, "ASYNC": False} for name, config in RQ_QUEUES.items()}  # noqa: F405

# django-rq postpones enqueue() until commit when called inside a transaction,
# and every test runs inside one.
RQ = {"COMMIT_MODE": "auto"}

# moto only stands in for S3 at addresses it has been told about.
os.environ["MOTO_S3_CUSTOM_ENDPOINTS"] = SEAWEED_ENDPOINT  # noqa: F405

# WhiteNoise warns on every request when collectstatic has not been run.
MIDDLEWARE = [name for name in MIDDLEWARE if "whitenoise" not in name]  # noqa: F405

# The default hasher is deliberately slow; it costs 0.5s per test that logs in.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
