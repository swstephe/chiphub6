import asyncio

from channels.generic.websocket import AsyncWebsocketConsumer
import redis

from django.conf import settings
from shared.task import TASK_STATUS_CHANNEL


class TaskStatusConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()
        self.pump = asyncio.create_task(self.forward())

    async def disconnect(self, code):
        self.pump.cancel()

    async def forward(self):
        async with redis.asyncio.from_url(settings.REDIS_URL) as client, client.pubsub() as pubsub:
            await pubsub.subscribe(TASK_STATUS_CHANNEL)
            async for message in pubsub.listen():
                if message["type"] == "message":
                    await self.send(text_data=message["data"].decode())
