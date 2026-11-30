"""``shared.task``: what ``enqueue``, the RQ callbacks and ``broadcast_task_status`` publish."""

from types import SimpleNamespace

import pytest

from shared.task import (
    broadcast_task_status,
    enqueue,
    on_job_failure,
    on_job_stopped,
    on_job_success,
)


class RecordingQueue:
    """Stands in for an RQ queue: records the call instead of running a job."""

    name = "contact"

    def enqueue(self, func_name, *args, **kwargs):
        """Remember the arguments and return a canned job."""
        self.func_name, self.args, self.kwargs = func_name, args, kwargs
        return SimpleNamespace(id="job-1")


JOB = SimpleNamespace(id="job-1", origin="contact", func_name="ms_contact.tasks.contact_get")


def test_enqueue_passes_the_task_path_and_arguments_through(task_events):
    queue = RecordingQueue()

    job = enqueue(queue, "ms_contact.tasks.contact_get", 7)

    assert job.id == "job-1"
    assert queue.func_name == "ms_contact.tasks.contact_get"
    assert queue.args == (7,)


def test_enqueue_announces_the_job_and_registers_callbacks(task_events):
    queue = RecordingQueue()

    enqueue(queue, "ms_contact.tasks.contact_get", 7)

    assert {"on_success", "on_failure", "on_stopped"} <= set(queue.kwargs)
    [event] = task_events()
    assert event["task_id"] == "job-1"
    assert event["status"] == "queued"
    assert event["queue"] == "contact"
    assert event["task"] == "ms_contact.tasks.contact_get"


def test_enqueue_with_notify_off_is_silent(task_events):
    queue = RecordingQueue()

    enqueue(queue, "ms_contact.tasks.contact_get", 7, notify=False)

    assert queue.kwargs == {}
    assert task_events() == []


def test_success_callback_reports_full_progress(task_events):
    on_job_success(JOB, connection=None, result=None)

    [event] = task_events()
    assert event["status"] == "success"
    assert event["progress"] == 100.0


def test_completion_events_name_the_task(task_events):
    on_job_success(JOB, connection=None, result=None)

    [event] = task_events()
    assert event["task"] == "ms_contact.tasks.contact_get"


def test_failure_callback_reports_the_error_text(task_events):
    error = ValueError("bad netlist")

    on_job_failure(JOB, None, ValueError, error, None)

    [event] = task_events()
    assert event["status"] == "failure"
    assert event["message"] == "bad netlist"


def test_stopped_callback_reports_stopped(task_events):
    on_job_stopped(JOB, connection=None)

    [event] = task_events()
    assert event["status"] == "stopped"


def test_progress_update_carries_message_and_extra_fields(task_events):
    broadcast_task_status(
        task_id="job-1", message="routing", progress=40.0, extra={"layer": "M3"}
    )

    [event] = task_events()
    assert event["status"] == "running"
    assert event["progress"] == 40.0
    assert event["message"] == "routing"
    assert event["layer"] == "M3"
    assert "updated_at" in event


def test_broadcast_outside_a_job_needs_a_task_id():
    with pytest.raises(ValueError):
        broadcast_task_status(message="orphan")
