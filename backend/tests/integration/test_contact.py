"""The contact API end to end: route, contract and the real task, on the in-memory database."""

import pytest

pytestmark = pytest.mark.django_db


def create(api, name="Ada Lovelace", email="ada@example.com"):
    """Create a contact through the API and return its JSON."""
    response = api.post("/contact/", {"name": name, "email": email})
    assert response.status_code == 200, response.content
    return response.json()


def test_create_returns_the_stored_contact(api):
    contact = create(api)

    assert contact["id"] > 0
    assert contact["name"] == "Ada Lovelace"
    assert contact["email"] == "ada@example.com"


def test_responses_use_camel_case_keys(api):
    contact = create(api)

    assert "createdAt" in contact
    assert "created_at" not in contact


def test_get_returns_one_contact(api):
    created = create(api)

    response = api.get(f"/contact/{created['id']}/")

    assert response.status_code == 200
    assert response.json() == created


def test_list_is_ordered_by_name(api):
    create(api, "Grace Hopper", "grace@example.com")
    create(api, "Ada Lovelace", "ada@example.com")

    names = [contact["name"] for contact in api.get("/contact/").json()]

    assert names == ["Ada Lovelace", "Grace Hopper"]


@pytest.mark.parametrize("search", [{"name": "grace"}, {"email": "grace@"}])
def test_list_filters_by_name_or_email(api, search):
    create(api, "Grace Hopper", "grace@example.com")
    create(api, "Ada Lovelace", "ada@example.com")

    names = [contact["name"] for contact in api.get("/contact/", **search).json()]

    assert names == ["Grace Hopper"]


def test_update_replaces_the_fields(api):
    created = create(api)

    response = api.put(
        f"/contact/{created['id']}/",
        {"name": "Ada King", "email": "countess@example.com"},
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Ada King"
    assert api.get(f"/contact/{created['id']}/").json()["email"] == "countess@example.com"


def test_delete_removes_the_contact(api):
    created = create(api)

    api.delete(f"/contact/{created['id']}/")

    assert api.get("/contact/").json() == []


def test_delete_answers_204_like_the_other_resources(api):
    created = create(api)

    response = api.delete(f"/contact/{created['id']}/")

    assert response.status_code == 204


def test_unknown_fields_are_rejected(api):
    response = api.post("/contact/", {"name": "Ada", "email": "a@example.com", "phone": "1"})

    assert response.status_code == 422


def test_missing_contact_reports_the_worker_error(api):
    response = api.get("/contact/999/")

    assert response.status_code == 502
    assert "does not exist" in response.json()["detail"]
