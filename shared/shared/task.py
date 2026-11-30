"""Task status events: jobs are enqueued so that their progress is published on Redis pub/sub.

The backend forwards the channel to browsers over a websocket (backend/api/tasks.py).
"""

from datetime import datetime, timezone
from enum import Enum
from functools import cache
from typing import Any

import django_rq
from pydantic import BaseModel, ConfigDict
from redis import Redis
from rq import get_current_job
from rq.callbacks import Callback
from rq.job import Job
from rq.queue import Queue

TASK_STATUS_CHANNEL = "task_status_updates"


class TaskStatus(str, Enum):
    """The states a task goes through, as reported in status events."""

    QUEUED = "queued"
    RUNNING = "running"
    SUCCESS = "success"
    FAILURE = "failure"
    STOPPED = "stopped"


class TaskStatusPayload(BaseModel):
    """One status event as published on ``TASK_STATUS_CHANNEL``. Extra fields are allowed."""

    model_config = ConfigDict(extra="allow")

    task_id: str
    status: TaskStatus
    updated_at: datetime
    message: str | None = None
    progress: float | None = None
    queue: str | None = None
    task: str | None = None


@cache
def redis() -> Redis:
    """The Redis connection events are published on (one per process)."""
    return django_rq.get_connection()


def describe(job: Job) -> dict[str, str | None]:
    """The queue and task name of ``job``, as extra fields for an event about it."""
    return {"queue": job.origin, "task": job.func_name}


def broadcast_task_status(
        *,
        task_id: str | None = None,
        status: TaskStatus = TaskStatus.RUNNING,
        message: str | None = None,
        progress: float | None = None,
        extra: dict[str, Any] | None = None
):
    """Publish a task status event.

    Called inside a running task it reports on that task by default, so tasks use
    it to send progress. Outside a job, ``task_id`` is required.
    """
    current = get_current_job()
    if current is None and task_id is None:
        raise ValueError("No task_id provided and not inside a job")
    payload = TaskStatusPayload(
        task_id=task_id or current.id,
        status=status,
        updated_at=datetime.now(timezone.utc),
        message=message,
        progress=progress,
    )
    if current is not None:
        payload.queue = current.origin
        payload.task = current.func_name

    if extra:
        payload = payload.model_copy(update=extra)

    redis().publish(
        TASK_STATUS_CHANNEL,
        payload.model_dump_json(exclude_none=True)
    )

# callbacks

def on_job_success(job: Job, connection: Redis, result: Any):
    """RQ callback, run by the worker: announce that ``job`` succeeded."""
    broadcast_task_status(
        task_id=job.id,
        status=TaskStatus.SUCCESS,
        message=f"{job.func_name} completed",
        progress=100.0,
        extra=describe(job),
    )


def on_job_failure(
        job: Job,
        connection: Redis,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: Any,
):
    """RQ callback, run by the worker: announce that ``job`` failed, with the exception text."""
    broadcast_task_status(
        task_id=job.id,
        status=TaskStatus.FAILURE,
        message=str(exc_value) if exc_value else f"{job.func_name} failed",
        extra=describe(job),
    )

def on_job_stopped(job: Job, connection: Redis):
    """RQ callback, run by the worker: announce that ``job`` was stopped."""
    broadcast_task_status(
        task_id=job.id,
        status=TaskStatus.STOPPED,
        message=f"{job.func_name} stopped",
        extra=describe(job),
    )


def enqueue(queue: Queue, func_name: str, *args, notify: bool = True, **kwargs) -> Job:
    """Put the task named ``func_name`` on ``queue`` and return its job.

    Unless ``notify`` is off, a "queued" event is published now and the worker
    publishes the outcome when the job ends.
    """
    if not notify:
        return queue.enqueue(func_name, *args, **kwargs)
    job = queue.enqueue(
        func_name, *args,
        on_success=Callback(on_job_success),
        on_failure=Callback(on_job_failure),
        on_stopped=Callback(on_job_stopped),
        **kwargs
    )
    broadcast_task_status(
        task_id=job.id,
        status=TaskStatus.QUEUED,
        message=f"{func_name} queued",
        extra={"queue": queue.name, "task": func_name},
    )
    return job
