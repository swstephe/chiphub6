"""Schemas used only by the backend's own routes."""

from typing import Any

from ninja import Schema


class TaskStatus(Schema):
    """The state of an RQ job, as returned by ``GET /api/task/{job_id}``."""

    job_id: str
    status: str
    result: Any = None
    meta: dict[str, Any] | None = None
