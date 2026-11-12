from redis import Redis
from rq import Worker

from chiphub_shared.config import REDIS_URL
from ms_contact.config import QUEUE_NAME


def main():
    redis = Redis.from_url(REDIS_URL)
    Worker([QUEUE_NAME], connection=redis).work()


if __name__ == "__main__":
    main()
