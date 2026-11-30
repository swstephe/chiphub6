"""Fixtures for every test: in-memory Redis, in-memory S3 and an API client."""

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
    redis.Redis,
    "from_url",
    lambda *args, **kwargs: fakeredis.FakeRedis(server=REDIS_SERVER),
).start()
mock.patch.object(
    redis.asyncio.Redis,
    "from_url",
    lambda *args, **kwargs: fakeredis.FakeAsyncRedis(server=REDIS_SERVER),
).start()


@pytest.fixture(autouse=True)
def fake_redis():
    """Empty the in-memory Redis before each test and return a client for it."""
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
        """Return the events published since the last call."""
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
        """Return the paths of all stored files."""
        listing = s3_client.list_objects_v2(Bucket=settings.SEAWEED_BUCKET_NAME)
        return [item["Key"] for item in listing.get("Contents", [])]

    with mock_aws():
        ensure_bucket()
        yield paths


@pytest.fixture
def api(client):
    """Helper around Django's test client, rooted at /api.

    post/put send JSON. post_form/put_form send multipart, as the routes that take
    an upload require: the JSON in a "body" field, plus file=(name, content) if given.
    """

    def send_form(method, path, body, file):
        """Send ``body``, and ``file`` if given, as a multipart request."""
        fields = {"body": json.dumps(body)}
        if file:
            fields["file"] = SimpleUploadedFile(*file)
        # Encoded here because the test client only encodes multipart itself for POST.
        return method(
            f"/api{path}",
            encode_multipart(BOUNDARY, fields),
            content_type=f"multipart/form-data; boundary={BOUNDARY}",
        )

    class Api:
        """Requests to paths under /api."""

        def get(self, path, **params):
            return client.get(f"/api{path}", params)

        def post(self, path, body=None):
            return client.post(f"/api{path}", body, content_type="application/json")

        def put(self, path, body):
            return client.put(f"/api{path}", body, content_type="application/json")

        def post_form(self, path, body, file=None):
            return send_form(client.post, path, body, file)

        def put_form(self, path, body, file=None):
            return send_form(client.put, path, body, file)

        def delete(self, path):
            return client.delete(f"/api{path}")

    return Api()
