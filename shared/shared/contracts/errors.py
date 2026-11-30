"""Errors raised by ``wait_for``. The API answers with their ``status``."""


class TaskError(Exception):
    """The task failed or was stopped in the worker (HTTP 502)."""

    status = 502


class TaskTimeout(TaskError):
    """The task had not finished when the caller stopped waiting (HTTP 504)."""

    status = 504
