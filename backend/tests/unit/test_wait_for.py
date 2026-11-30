"""``wait_for``: how each job outcome is returned or raised."""

from types import SimpleNamespace

import pytest
from rq.results import Result

from shared.contracts.base import wait_for
from shared.contracts.errors import TaskError, TaskTimeout


def job_with(result):
    """A job whose worker has produced ``result`` (None = nothing yet)."""
    return SimpleNamespace(
        id="job-1",
        func_name="ms_contact.tasks.contact_get",
        latest_result=lambda timeout: result,
    )


def result(type, **fields):
    """An RQ result of the given type."""
    return Result("job-1", type, connection=None, **fields)


def test_returns_the_value_of_a_successful_job():
    job = job_with(result(Result.Type.SUCCESSFUL, return_value={"id": 1}))

    assert wait_for(job) == {"id": 1}


def test_failed_job_raises_with_the_last_traceback_line():
    traceback = "Traceback (most recent call last):\n  ...\nValueError: bad netlist\n"
    job = job_with(result(Result.Type.FAILED, exc_string=traceback))

    with pytest.raises(TaskError) as error:
        wait_for(job)

    assert str(error.value) == "ValueError: bad netlist"
    assert error.value.status == 502


def test_stopped_job_raises_naming_the_outcome():
    job = job_with(result(Result.Type.STOPPED))

    with pytest.raises(TaskError) as error:
        wait_for(job)

    assert str(error.value) == "STOPPED"


def test_no_result_in_time_raises_a_timeout():
    with pytest.raises(TaskTimeout) as error:
        wait_for(job_with(None), timeout=5)

    assert error.value.status == 504
    assert "ms_contact.tasks.contact_get" in str(error.value)
    assert "5s" in str(error.value)


def test_timeout_message_names_the_job_so_the_client_can_poll_it():
    with pytest.raises(TaskTimeout) as error:
        wait_for(job_with(None))

    assert "job-1" in str(error.value)


def test_timeout_is_passed_to_rq():
    seen = {}
    job = SimpleNamespace(
        id="job-1",
        func_name="f",
        latest_result=lambda timeout: (
            seen.update(timeout=timeout) or result(Result.Type.SUCCESSFUL)
        ),
    )

    wait_for(job, timeout=7)

    assert seen == {"timeout": 7}
