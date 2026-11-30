"""``api.files.stored``: where an upload is put and when it is removed again."""

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from api.files import stored
from shared.contracts.errors import TaskError, TaskTimeout
from shared.dependencies import get_store


def upload():
    """A small markdown upload."""
    return SimpleUploadedFile("notes.md", b"# Notes")


def test_upload_is_stored_under_its_own_name_in_the_folder(stored_files):
    with stored("doc", upload()) as path:
        pass

    assert path.startswith("doc/")
    assert path.endswith("/notes.md")
    assert get_store().get_bytes(path) == b"# Notes"


def test_upload_is_removed_when_the_job_fails(stored_files):
    with pytest.raises(TaskError):
        with stored("doc", upload()):
            raise TaskError("worker crashed")

    assert stored_files() == []


def test_upload_is_kept_when_the_job_is_still_running(stored_files):
    with pytest.raises(TaskTimeout):
        with stored("doc", upload()) as path:
            raise TaskTimeout("still running")

    assert stored_files() == [path]
