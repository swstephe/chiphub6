"""Routes that belong to no service: a health check and job status."""

import django_rq

from ninja import Router

from rq.exceptions import NoSuchJobError
from rq.job import Job

from api.schemas import TaskStatus

router = Router(tags=["api"], by_alias=True)


@router.get("/hello/", response=str)
def api_test(request):
    """Health check."""
    return "Hello World"


@router.get("/task/{job_id}", response=TaskStatus)
def api_task(request, job_id: str):
    """Report the status, result and meta of an RQ job, or ``not_found``."""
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
