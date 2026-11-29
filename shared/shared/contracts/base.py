from rq.job import Job

import django_rq

from shared.contracts.errors import TaskError, TaskTimeout
from shared.task import enqueue


def service(name: str):
    queue = django_rq.get_queue(name)

    def call(func: str, *args, **options) -> Job:
        return enqueue(queue, f"ms_{name}.tasks.{func}", *args, **options)

    return call


def wait_for(job: Job, timeout: int = 60):
    result = job.latest_result(timeout=timeout)
    if result is None:
        raise TaskTimeout(f"{job.func_name} still running after {timeout}s (task {job.id})")
    if result.type == result.Type.SUCCESSFUL:
        return result.return_value
    detail = (result.exc_string or result.type.name).strip().splitlines()[-1]
    raise TaskError(detail)
