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


@cache
def redis() -> Redis:
    return django_rq.get_connection()


def describe(job: Job) -> dict[str, str | None]:
    return {"queue": job.origin, "task": job.func_name}


def broadcast_task_status(
        *,
        task_id: str | None = None,
        status: TaskStatus = TaskStatus.RUNNING,
        message: str | None = None,
        progress: float | None = None,
        extra: dict[str, Any] | None = None
):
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
    broadcast_task_status(
        task_id=job.id,
        status=TaskStatus.FAILURE,
        message=str(exc_value) if exc_value else f"{job.func_name} failed",
        extra=describe(job),
    )

def on_job_stopped(job: Job, connection: Redis):
    broadcast_task_status(
        task_id=job.id,
        status=TaskStatus.STOPPED,
        message=f"{job.func_name} stopped",
        extra=describe(job),
    )


def enqueue(queue: Queue, func_name: str, *args, notify: bool = True, **kwargs) -> Job:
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
