from redis import Redis
from rq import Queue  # noqa: F401
from rq.job import Job  # noqa: F401

from chiphub_shared.config import REDIS_URL


redis = Redis.from_url(REDIS_URL)
