"""The message API end to end, including body files and sending in the background."""

import pytest

from shared.contact.models import ContactModel
from shared.dependencies import get_store
from shared.message.models import MessageModel, MessageRecipientModel

# Every test here creates a message, and creating one uploads its body file.
pytestmark = [pytest.mark.django_db, pytest.mark.usefixtures("stored_files")]


@pytest.fixture
def ada():
    """A stored contact."""
    return ContactModel.objects.create(name="Ada Lovelace", email="ada@example.com")


@pytest.fixture
def grace():
    """Another stored contact."""
    return ContactModel.objects.create(name="Grace Hopper", email="grace@example.com")


def create(api, sender, title="Tape-out schedule", **recipients):
    """Create a draft from ``sender`` through the API and return its JSON."""
    response = api.post_form(
        "/message/",
        {"title": title, "sender": str(sender.id), **recipients},
        ("body.md", b"See attached schedule."),
    )
    assert response.status_code == 200, response.content
    return response.json()


def titles(response):
    """The titles in a list response, in order."""
    assert response.status_code == 200, response.content
    return [message["title"] for message in response.json()]


def test_create_stores_an_unsent_draft(api, ada):
    message = create(api, ada)

    assert message["title"] == "Tape-out schedule"
    assert message["sender"]["name"] == "Ada Lovelace"
    assert message["sent"] is False
    assert message["sentAt"] is None


def test_create_stores_each_kind_of_recipient(api, ada, grace):
    message = create(api, ada, recipientsTo=["grace@example.com"], recipientsCc=["ada@example.com"])

    stored = {
        (row.contact.name, row.kind)
        for row in MessageRecipientModel.objects.filter(message_id=message["id"])
    }
    assert stored == {("Grace Hopper", "to"), ("Ada Lovelace", "cc")}


def test_response_includes_the_recipients(api, ada, grace):
    message = create(api, ada, recipientsTo=["grace@example.com"])

    assert [person["name"] for person in message["recipientsTo"]] == ["Grace Hopper"]


def test_get_returns_one_message(api, ada):
    created = create(api, ada)

    response = api.get(f"/message/{created['id']}/")

    assert response.status_code == 200
    assert response.json() == created


def test_list_filters_by_title_and_sender(api, ada, grace):
    create(api, ada, "Tape-out schedule")
    create(api, grace, "Lab access")

    assert sorted(titles(api.get("/message/"))) == ["Lab access", "Tape-out schedule"]
    assert titles(api.get("/message/", title="lab")) == ["Lab access"]
    assert titles(api.get("/message/", sender="ada@")) == ["Tape-out schedule"]


def test_list_filters_by_recipient(api, ada, grace):
    create(api, ada, "Tape-out schedule", recipientsTo=["grace@example.com"])
    create(api, grace, "Lab access", recipientsTo=["ada@example.com"])

    assert titles(api.get("/message/", recipients=["grace"])) == ["Tape-out schedule"]


def test_create_stores_the_uploaded_body_at_the_returned_path(api, ada, stored_files):
    message = create(api, ada)

    assert message["path"].startswith("message/")
    assert message["path"].endswith("/body.md")
    assert stored_files() == [message["path"]]
    assert get_store().get_bytes(message["path"]) == b"See attached schedule."


def test_content_returns_the_stored_body(api, ada):
    created = create(api, ada)

    response = api.get(f"/message/{created['id']}/content/")

    assert response.status_code == 200
    assert response.json() == "See attached schedule."


def test_upload_is_removed_when_the_create_job_fails(api, stored_files):
    response = api.post_form(
        "/message/",
        {"title": "Tape-out schedule", "sender": "999"},
        ("body.md", b"See attached schedule."),
    )

    assert response.status_code == 502
    assert stored_files() == []


def test_update_replaces_the_title_and_the_body(api, ada, stored_files):
    created = create(api, ada)

    response = api.put_form(
        f"/message/{created['id']}/",
        {"title": "Tape-out moved", "sender": created["sender"]},
        ("moved.md", b"New date."),
    )

    assert response.status_code == 200, response.content
    updated = response.json()
    assert updated["title"] == "Tape-out moved"
    assert get_store().get_bytes(updated["path"]) == b"New date."
    # The body it replaced is gone.
    assert stored_files() == [updated["path"]]


def test_update_without_a_file_changes_the_title_and_keeps_the_body(api, ada, stored_files):
    created = create(api, ada)

    response = api.put_form(
        f"/message/{created['id']}/", {"title": "Tape-out moved", "sender": created["sender"]}
    )

    assert response.status_code == 200, response.content
    assert response.json()["title"] == "Tape-out moved"
    assert response.json()["path"] == created["path"]
    assert stored_files() == [created["path"]]


def test_update_replaces_the_recipients(api, ada, grace):
    created = create(api, ada, recipientsTo=["grace@example.com"])
    [grace_contact] = created["recipientsTo"]

    response = api.put_form(
        f"/message/{created['id']}/",
        {"title": created["title"], "sender": created["sender"], "recipientsCc": [grace_contact]},
    )

    assert response.status_code == 200, response.content
    assert response.json()["recipientsTo"] == []
    assert [person["name"] for person in response.json()["recipientsCc"]] == ["Grace Hopper"]


def test_send_runs_in_the_background_and_marks_the_message_sent(api, ada):
    created = create(api, ada)

    response = api.post(f"/message/{created['id']}/send/")

    assert response.status_code == 200
    assert isinstance(response.json(), str)  # the job id, not the message
    message = MessageModel.objects.get(pk=created["id"])
    assert message.sent is True
    assert message.sent_at is not None


def test_send_broadcasts_queued_and_success_events(api, ada, task_events):
    created = create(api, ada)
    task_events()  # discard the events from create

    job_id = api.post(f"/message/{created['id']}/send/").json()

    # Jobs run inside enqueue() here, so "success" is published before "queued".
    events = {event["status"]: event for event in task_events()}
    assert set(events) == {"queued", "success"}
    assert events["queued"]["task_id"] == events["success"]["task_id"] == job_id
    assert events["queued"]["task"] == "ms_message.tasks.message_send"
    assert events["queued"]["queue"] == "message"


def test_delete_removes_the_message_and_its_body(api, ada, stored_files):
    created = create(api, ada)

    response = api.delete(f"/message/{created['id']}/")

    assert response.status_code == 204
    assert titles(api.get("/message/")) == []
    assert stored_files() == []


def test_delete_does_not_broadcast(api, ada, task_events):
    created = create(api, ada)
    task_events()

    api.delete(f"/message/{created['id']}/")

    assert task_events() == []
