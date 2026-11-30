"""The routes that belong to no service: health check and job status."""

import pytest

from shared.contact.models import ContactModel
from shared.message.models import MessageModel

pytestmark = pytest.mark.django_db


def test_hello(api):
    response = api.get("/hello/")

    assert response.status_code == 200
    assert response.json() == "Hello World"


def test_unknown_job_is_reported_as_not_found(api):
    response = api.get("/task/no-such-job")

    assert response.status_code == 200
    assert response.json()["status"] == "not_found"


def test_finished_job_exposes_its_result(api):
    ada = ContactModel.objects.create(name="Ada Lovelace", email="ada@example.com")
    message = MessageModel.objects.create(title="Hello", path="message/body.md", sender=ada)
    job_id = api.post(f"/message/{message.id}/send/").json()

    response = api.get(f"/task/{job_id}")

    assert response.status_code == 200, response.content
    task = response.json()
    assert task["job_id"] == job_id
    assert task["status"] == "finished"
    assert task["result"]["id"] == message.id
    assert task["result"]["sent"] is True
