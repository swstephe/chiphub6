from typing import Any
from rq.job import Job


def wait_for(job: Job):
    result = job.latest_result(timeout=60)
    if result and result.type == result.Type.SUCCESSFUL:
        return result.return_value
    raise Exception("Failed to complete")
