"""The todo API end to end."""

import pytest

pytestmark = pytest.mark.django_db


def create(api, item="Buy milk"):
    """Create a todo through the API and return its JSON."""
    response = api.post("/todo/", {"item": item})
    assert response.status_code == 200, response.content
    return response.json()


def test_create_starts_not_done(api):
    todo = create(api)

    assert todo["item"] == "Buy milk"
    assert todo["done"] is False
    assert todo["completedAt"] is None


def test_get_and_list(api):
    created = create(api)

    assert api.get(f"/todo/{created['id']}/").json() == created
    assert api.get("/todo/").json() == [created]


def test_list_filters_by_search_text(api):
    create(api, "Buy milk")
    create(api, "Call the fab")

    items = [todo["item"] for todo in api.get("/todo/", search="fab").json()]

    assert items == ["Call the fab"]


def test_update_changes_the_text(api):
    created = create(api)

    response = api.put(f"/todo/{created['id']}/", {"item": "Buy oat milk"})

    assert response.status_code == 200
    assert response.json()["item"] == "Buy oat milk"


def test_complete_marks_done_with_a_timestamp(api):
    created = create(api)

    response = api.post(f"/todo/{created['id']}/complete/")

    assert response.status_code == 200
    assert response.json()["done"] is True
    assert response.json()["completedAt"] is not None


def test_complete_can_be_undone(api):
    created = create(api)
    api.post(f"/todo/{created['id']}/complete/")

    response = api.post(f"/todo/{created['id']}/complete/?done=false")

    assert response.status_code == 200
    assert response.json()["done"] is False
    assert response.json()["completedAt"] is None


def test_delete_removes_the_todo(api):
    created = create(api)

    response = api.delete(f"/todo/{created['id']}/")

    assert response.status_code == 204
    assert api.get("/todo/").json() == []
