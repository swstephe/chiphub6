from redis import Redis
from rq import Queue  # noqa: F401
from rq.job import Job  # noqa: F401

from shared.settings import REDIS_URL


redis = Redis.from_url(REDIS_URL)
