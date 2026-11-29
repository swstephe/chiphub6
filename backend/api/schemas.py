from typing import Any

from ninja import Schema


class TaskStatus(Schema):
    job_id: str
    status: str
    result: Any = None
    meta: dict[str, Any] | None = None
