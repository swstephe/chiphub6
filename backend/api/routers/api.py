from typing import Any

import django_rq

from ninja import Router, Schema

from rq.exceptions import NoSuchJobError
from rq.job import Job

router = Router(tags=["api"], by_alias=True)


class TaskStatus(Schema):
    job_id: str
    status: str
    result: Any = None
    meta: dict[str, Any] | None = None


@router.get("/hello/", response=str)
def api_test(request):
    return "Hello World"


@router.get("/task/{job_id}", response=TaskStatus)
def api_task(request, job_id: str):
    connection = django_rq.get_connection()

    try:
        job = Job.fetch(job_id, connection=connection)
    except NoSuchJobError:
        return TaskStatus(job_id=job_id, status="not_found")
    return TaskStatus(
        job_id=job.id,
        status=job.get_status(),
        result=job.return_value(),
        meta=job.meta,
    )
