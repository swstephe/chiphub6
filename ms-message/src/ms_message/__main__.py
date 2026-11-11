from redis import Redis
from rq import Worker

from ms_message.config import REDIS_URL, QUEUE_NAME


def main():
    redis = Redis.from_url(REDIS_URL)
    Worker([QUEUE_NAME], connection=redis).work()


if __name__ == "__main__":
    main()
