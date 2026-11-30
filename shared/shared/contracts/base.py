"""How callers reach a service: enqueue its tasks by name and, if needed, wait for the result."""

from rq.job import Job

import django_rq

from shared.contracts.errors import TaskError, TaskTimeout
from shared.task import enqueue


def service(name: str):
    """Return ``call(func, *args, **options)`` for the service called ``name``.

    ``call`` enqueues ``ms_<name>.tasks.<func>`` on the ``<name>`` queue. Tasks are
    named by string, so callers never import worker code.
    """
    queue = django_rq.get_queue(name)

    def call(func: str, *args, **options) -> Job:
        """Enqueue one of the service's tasks; ``options`` are passed to ``shared.task.enqueue``."""
        return enqueue(queue, f"ms_{name}.tasks.{func}", *args, **options)

    return call


def wait_for(job: Job, timeout: int = 60):
    """Block until ``job`` ends and return what the task returned.

    Raises ``TaskTimeout`` if it is still running after ``timeout`` seconds, and
    ``TaskError`` if it failed (with the last line of the worker's traceback) or
    was stopped.
    """
    result = job.latest_result(timeout=timeout)
    if result is None:
        raise TaskTimeout(f"{job.func_name} still running after {timeout}s (task {job.id})")
    if result.type == result.Type.SUCCESSFUL:
        return result.return_value
    detail = (result.exc_string or result.type.name).strip().splitlines()[-1]
    raise TaskError(detail)
