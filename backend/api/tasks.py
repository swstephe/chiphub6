"""Websocket endpoint that streams task status events to the browser."""

import asyncio

import redis
from channels.generic.websocket import AsyncWebsocketConsumer
from django.conf import settings

from shared.task import TASK_STATUS_CHANNEL


class TaskStatusConsumer(AsyncWebsocketConsumer):
    """Forwards every event published on ``TASK_STATUS_CHANNEL`` to one connected client."""

    async def connect(self):
        """Accept the socket and start forwarding in the background."""
        await self.accept()
        self.pump = asyncio.create_task(self.forward())

    async def disconnect(self, code):
        """Stop forwarding."""
        self.pump.cancel()

    async def forward(self):
        """Relay events from Redis pub/sub to the socket until cancelled."""
        async with redis.asyncio.from_url(settings.REDIS_URL) as client, client.pubsub() as pubsub:
            await pubsub.subscribe(TASK_STATUS_CHANNEL)
            async for message in pubsub.listen():
                if message["type"] == "message":
                    await self.send(text_data=message["data"].decode())
