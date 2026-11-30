"""Task status events published to Redis reach a connected websocket client."""

import asyncio
import json

import pytest
from channels.testing import WebsocketCommunicator

from shared.task import TASK_STATUS_CHANNEL, TaskStatus, broadcast_task_status


def test_published_task_events_reach_the_websocket(fake_redis):
    from backend.asgi import application

    async def scenario():
        socket = WebsocketCommunicator(application, "/ws/task-updates")
        connected, _ = await socket.connect()
        assert connected

        # The consumer subscribes in the background after accepting.
        async with asyncio.timeout(1):
            while not fake_redis.pubsub_numsub(TASK_STATUS_CHANNEL)[0][1]:
                await asyncio.sleep(0.01)

        broadcast_task_status(task_id="job-1", status=TaskStatus.SUCCESS, message="done")
        event = json.loads(await socket.receive_from(timeout=1))
        await socket.disconnect()
        return event

    event = asyncio.run(scenario())

    assert event["task_id"] == "job-1"
    assert event["status"] == "success"
    assert event["message"] == "done"
