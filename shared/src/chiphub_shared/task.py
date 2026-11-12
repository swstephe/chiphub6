from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict
from redis import Redis
from rq import get_current_job
from rq.callbacks import Callback
from rq.job import Job
from rq.queue import Queue

from chiphub_shared.queue import redis

TASK_STATUS_CHANNEL = "task_status_updates"


class TaskStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCESS = "success"
    FAILURE = "failure"
    STOPPED = "stopped"


class TaskStatusPayload(BaseModel):
    model_config = ConfigDict(extra="allow")

    task_id: str
    status: TaskStatus
    updated_at: datetime
    message: str | None = None
    progress: float | None = None
    queue: str | None = None
    task: str | None = None


def broadcast_task_status(
        *,
        task_id: str,
        status: TaskStatus = TaskStatus.RUNNING,
        message: str | None = None,
        progress: float | None = None,
        extra: dict[str, Any] | None = None
):
    current = get_current_job()
    payload = TaskStatusPayload(
        task_id=task_id,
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

    redis.publish(
        TASK_STATUS_CHANNEL,
        payload.model_dump_json(exclude_none=True)
    )

# callbacks

def on_job_success(job: Job, connection: Redis, result: Any):
    broadcast_task_status(
        task_id=job.id,
        status=TaskStatus.SUCCESS,
        message=f"{job.func_name} completed",
        progress=100.0,
    )


def on_job_failure(
        job: Job,
        connection: Redis,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: Any,
):
    broadcast_task_status(
        task_id=job.id,
        status=TaskStatus.FAILURE,
        message=str(exc_value) if exc_value else f"{job.func_name} failed",
    )

def on_job_stopped(job: Job, connection: Redis):
    broadcast_task_status(
        task_id=job.id,
        status=TaskStatus.STOPPED,
        message=f"{job.func_name} stopped",
    )


def default_callback_kwargs(kwargs: dict[str, Any]) -> dict[str, Any]:
    kwargs = dict(kwargs)
    kwargs.setdefault("on_success", Callback(on_job_success))
    kwargs.setdefault("on_failure", Callback(on_job_failure))
    kwargs.setdefault("on_stopped", Callback(on_job_stopped))
    return kwargs


def enqueue(queue: Queue, func_name: str, *args, **kwargs) -> Job:
    kwargs = default_callback_kwargs(kwargs)
    job = queue.enqueue(func_name, *args, **kwargs)
    broadcast_task_status(
        task_id=job.id,
        status=TaskStatus.QUEUED,
        message=f"{func_name} queued",
        extra={"queue": queue.name, "task": func_name}
    )
    return job
