import json
from unittest import mock

import fakeredis
import pytest
import redis
from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test.client import BOUNDARY, encode_multipart
from moto import mock_aws

# One in-memory Redis for the whole run. Every client the app builds from a URL
# (django-rq queues, the publish connection, the websocket subscriber) lands here.
# Patched at import time because the contracts create their queues on import.
REDIS_SERVER = fakeredis.FakeServer()
mock.patch.object(
    redis.Redis, "from_url",
    lambda *args, **kwargs: fakeredis.FakeRedis(server=REDIS_SERVER),
).start()
mock.patch.object(
    redis.asyncio.Redis, "from_url",
    lambda *args, **kwargs: fakeredis.FakeAsyncRedis(server=REDIS_SERVER),
).start()


@pytest.fixture(autouse=True)
def fake_redis():
    client = fakeredis.FakeRedis(server=REDIS_SERVER)
    client.flushall()
    return client


@pytest.fixture
def task_events(fake_redis):
    """Call the fixture to get the task-status events published since the test began."""
    from shared.task import TASK_STATUS_CHANNEL

    pubsub = fake_redis.pubsub(ignore_subscribe_messages=True)
    pubsub.subscribe(TASK_STATUS_CHANNEL)
    pubsub.get_message()  # consume the subscribe confirmation

    def drain() -> list[dict]:
        events = []
        while (message := pubsub.get_message()) is not None:
            events.append(json.loads(message["data"]))
        return events

    yield drain
    pubsub.close()


@pytest.fixture
def stored_files():
    """In-memory S3 in place of SeaweedFS. Call the fixture to list the stored paths."""
    from shared.adapters.store.seaweed import ensure_bucket, s3_client

    def paths() -> list[str]:
        listing = s3_client.list_objects_v2(Bucket=settings.SEAWEED_BUCKET_NAME)
        return [item["Key"] for item in listing.get("Contents", [])]

    with mock_aws():
        ensure_bucket()
        yield paths


@pytest.fixture
def api(client):
    """JSON helper around Django's test client, rooted at /api.

    Pass file=(name, content) to send the body and an upload as multipart instead.
    """

    def send(method, path, body, file):
        if file is None:
            return method(f"/api{path}", body, content_type="application/json")
        # Encoded here because the test client only encodes multipart itself for POST.
        fields = {"body": json.dumps(body), "file": SimpleUploadedFile(*file)}
        return method(
            f"/api{path}",
            encode_multipart(BOUNDARY, fields),
            content_type=f"multipart/form-data; boundary={BOUNDARY}",
        )

    class Api:
        def get(self, path, **params):
            return client.get(f"/api{path}", params)

        def post(self, path, body=None, file=None):
            return send(client.post, path, body, file)

        def put(self, path, body, file=None):
            return send(client.put, path, body, file)

        def delete(self, path):
            return client.delete(f"/api{path}")

    return Api()
