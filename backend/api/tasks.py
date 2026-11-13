"""Forward Redis ``task_status_updates`` publishes into the Channels group.

Microservices and shared ``enqueue()`` publish JSON on Redis. This process
subscribes and re-broadcasts into ``task_updates`` so WebSocket clients receive
them.
"""
import json
import logging
from typing import Any

from asgiref.sync import async_to_sync
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.layers import get_channel_layer

from chiphub_shared.queue import redis
from chiphub_shared.task import TASK_STATUS_CHANNEL

log = logging.getLogger(__name__)

TASK_UPDATES_GROUP = "task_updates"


class TaskStatusConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add(TASK_UPDATES_GROUP, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        await self.channel_layer.group_discard(TASK_UPDATES_GROUP, self.channel_name)

    async def task_status_update(self, event):
        # Channels maps group_send type "task_status_update" → this handler.
        payload = event["payload"]
        await self.send(text_data=json.dumps(payload))


def forward_to_channels(payload: dict[str, Any]):
    channel_layer = get_channel_layer()
    if channel_layer is None:
        log.warning("No channel layer configured; dropping task status update")
        return

    async_to_sync(channel_layer.group_send)(
        TASK_UPDATES_GROUP,
        {
            "type": "task_status_update",
            "payload": payload,
        },
    )


def run_task_status_bridge():
    """Block forever, forwarding Redis pub/sub messages to Channels."""
    pubsub = redis.pubsub(ignore_subscribe_messages=True)
    pubsub.subscribe(TASK_STATUS_CHANNEL)

    log.info("Listening for task status on Redis Channel %r", TASK_STATUS_CHANNEL)

    for message in pubsub.listen():
        if message.get("type") != "message":
            continue

        raw = message["data"]
        if isinstance(raw, bytes):
            raw = raw.decode("utf-8")

        try:
            payload = json.loads(raw)
        except (TypeError, json.JSONDecodeError):
            log.exception("Invalid task status payload: %r", raw)
            continue

        if not isinstance(payload, dict) or "task_id" not in payload:
            log.warning("Ignoring malformed task status payload: %r", payload)
            continue

        try:
            forward_to_channels(payload)
        except Exception:
            log.exception("Failed to forward task status for %s", payload.get("task_id"))
