"""The event API end to end."""

from datetime import datetime, timezone

import pytest

from shared.contact.models import ContactModel
from shared.event.models import EventAttendeeModel, EventModel

pytestmark = pytest.mark.django_db


def at(day: int) -> datetime:
    """5 pm UTC on the given day of December 2026."""
    return datetime(2026, 12, day, 17, 0, tzinfo=timezone.utc)


@pytest.fixture
def ada():
    """A stored contact."""
    return ContactModel.objects.create(name="Ada Lovelace", email="ada@example.com")


@pytest.fixture
def grace():
    """Another stored contact."""
    return ContactModel.objects.create(name="Grace Hopper", email="grace@example.com")


@pytest.fixture
def events(ada, grace):
    """Seeded through the ORM so the read tests do not depend on event_create."""
    review = EventModel.objects.create(title="Design review", start=at(10), end=at(10))
    review.attendees.set([ada, grace])
    standup = EventModel.objects.create(
        title="Standup", description="Daily sync", start=at(3), end=at(3)
    )
    standup.attendees.set([ada])
    return {"review": review, "standup": standup}


def titles(response):
    """The titles in a list response, in order."""
    assert response.status_code == 200, response.content
    return [event["title"] for event in response.json()]


def test_list_is_ordered_by_start_and_includes_attendees(api, events):
    response = api.get("/event/")

    assert titles(response) == ["Standup", "Design review"]
    review = response.json()[1]
    assert sorted(person["name"] for person in review["attendees"]) == [
        "Ada Lovelace",
        "Grace Hopper",
    ]


def test_list_filters_by_title_or_description(api, events):
    assert titles(api.get("/event/", title="review")) == ["Design review"]
    assert titles(api.get("/event/", description="daily")) == ["Standup"]


def test_list_filters_by_date_range(api, events):
    assert titles(api.get("/event/", after=at(5).isoformat())) == ["Design review"]
    assert titles(api.get("/event/", before=at(5).isoformat())) == ["Standup"]


def test_list_filters_by_attendee_without_duplicates(api, events):
    assert titles(api.get("/event/", attendee="grace")) == ["Design review"]
    # "a" matches both attendees of the review; it must still appear once.
    assert titles(api.get("/event/", attendee="a")) == ["Standup", "Design review"]


def test_get_returns_one_event(api, events):
    response = api.get(f"/event/{events['standup'].id}/")

    assert response.status_code == 200
    assert response.json()["title"] == "Standup"
    assert [person["name"] for person in response.json()["attendees"]] == ["Ada Lovelace"]


def test_create_stores_the_event_and_its_attendees(api, ada):
    response = api.post(
        "/event/",
        {
            "title": "Kickoff",
            "start": at(1).isoformat(),
            "end": at(1).isoformat(),
            "attendees": ["ada@example.com"],
        },
    )

    assert response.status_code == 200, response.content
    assert response.json()["title"] == "Kickoff"
    assert [person["name"] for person in response.json()["attendees"]] == ["Ada Lovelace"]


def test_update_changes_the_fields(api, events):
    response = api.put(
        f"/event/{events['standup'].id}/",
        {"title": "Daily standup", "start": at(4).isoformat(), "end": at(4).isoformat()},
    )

    assert response.status_code == 200, response.content
    assert response.json()["title"] == "Daily standup"


def test_update_replaces_the_attendees(api, events):
    response = api.put(
        f"/event/{events['standup'].id}/",
        {
            "title": "Standup",
            "start": at(3).isoformat(),
            "end": at(3).isoformat(),
            "attendees": ["grace@example.com"],
        },
    )

    assert response.status_code == 200, response.content
    assert [person["name"] for person in response.json()["attendees"]] == ["Grace Hopper"]


def test_respond_records_the_attendee_status(api, events, ada):
    event = events["standup"]

    response = api.post(f"/event/{event.id}/?attendee=ada@example.com&status=accepted")

    assert response.status_code == 200, response.content
    attendee = EventAttendeeModel.objects.get(event=event, contact=ada)
    assert attendee.status == EventAttendeeModel.Status.ACCEPTED


def test_delete_removes_the_event(api, events):
    response = api.delete(f"/event/{events['standup'].id}/")

    assert response.status_code == 204
    assert titles(api.get("/event/")) == ["Design review"]
