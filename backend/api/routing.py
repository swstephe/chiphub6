"""Websocket URL routes."""

from django.urls import path

from api.tasks import TaskStatusConsumer

websocket_urlpatterns = [
    path("ws/task-updates", TaskStatusConsumer.as_asgi()),  # type: ignore
]
