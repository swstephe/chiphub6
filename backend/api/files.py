"""Storing the files uploaded to routes."""

from contextlib import contextmanager
from uuid import uuid4

from ninja import UploadedFile

from shared.contracts.errors import TaskError, TaskTimeout
from shared.dependencies import get_store


@contextmanager
def stored(folder: str, file: UploadedFile):
    """Save an upload and yield its path; remove it again if the job given the path fails."""
    store = get_store()
    path = f"{folder}/{uuid4().hex}/{file.name}"
    store.put_bytes(file.read(), path)
    try:
        yield path
    except TaskTimeout:
        raise  # the job is still running and may yet record the path
    except TaskError:
        store.delete(path)
        raise
