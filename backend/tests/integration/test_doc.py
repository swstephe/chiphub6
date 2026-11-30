"""The doc API end to end, including the files it keeps in the object store."""

import pytest

from shared.dependencies import get_store
from shared.doc.models import DocModel

# Every test here creates or deletes a doc, and both touch the file store.
pytestmark = [pytest.mark.django_db, pytest.mark.usefixtures("stored_files")]


def create(api, title="Design notes", file=("design.md", b"# Design")):
    """Create a doc through the API and return its JSON."""
    response = api.post_form("/doc/", {"title": title}, file)
    assert response.status_code == 200, response.content
    return response.json()


def test_create_and_get(api):
    created = create(api)

    fetched = api.get(f"/doc/{created['id']}/").json()

    assert fetched == created
    assert fetched["title"] == "Design notes"


def test_create_stores_the_uploaded_file_at_the_returned_path(api, stored_files):
    created = create(api)

    assert created["path"].startswith("doc/")
    assert created["path"].endswith("/design.md")
    assert stored_files() == [created["path"]]
    assert get_store().get_bytes(created["path"]) == b"# Design"


def test_create_accepts_an_empty_file(api):
    created = create(api, "Untitled", ("untitled.md", b""))

    assert api.get(f"/doc/{created['id']}/content/").json() == ""


def test_content_returns_the_stored_text(api):
    created = create(api)

    response = api.get(f"/doc/{created['id']}/content/")

    assert response.status_code == 200
    assert response.json() == "# Design"


def test_create_without_a_file_is_rejected(api, stored_files):
    response = api.post_form("/doc/", {"title": "Design notes"})

    assert response.status_code == 422
    assert stored_files() == []
    assert not DocModel.objects.exists()


def test_two_uploads_with_the_same_name_do_not_collide(api):
    first = create(api, "Design notes", ("notes.md", b"first"))
    second = create(api, "Test plan", ("notes.md", b"second"))

    assert get_store().get_bytes(first["path"]) == b"first"
    assert get_store().get_bytes(second["path"]) == b"second"


def test_list_is_ordered_by_title_and_filters_by_title(api):
    create(api, "Test plan")
    create(api, "Design notes")

    assert [doc["title"] for doc in api.get("/doc/").json()] == ["Design notes", "Test plan"]
    assert [doc["title"] for doc in api.get("/doc/", title="plan").json()] == ["Test plan"]


def test_update_replaces_the_title_and_the_file(api, stored_files):
    created = create(api)

    response = api.put_form(f"/doc/{created['id']}/", {"title": "Design v2"}, ("v2.md", b"# v2"))

    assert response.status_code == 200, response.content
    updated = response.json()
    assert updated["title"] == "Design v2"
    assert updated["path"].endswith("/v2.md")
    assert get_store().get_bytes(updated["path"]) == b"# v2"
    # The file it replaced is gone.
    assert stored_files() == [updated["path"]]


def test_update_without_a_file_changes_the_title_and_keeps_the_file(api, stored_files):
    created = create(api)

    response = api.put_form(f"/doc/{created['id']}/", {"title": "Renamed"})

    assert response.status_code == 200, response.content
    assert response.json()["title"] == "Renamed"
    assert response.json()["path"] == created["path"]
    assert stored_files() == [created["path"]]
    assert get_store().get_bytes(created["path"]) == b"# Design"


def test_update_sent_as_plain_json_is_rejected(api):
    created = create(api)

    response = api.put(f"/doc/{created['id']}/", {"title": "Renamed"})

    assert response.status_code == 422


def test_update_of_a_missing_doc_stores_nothing(api, stored_files):
    response = api.put_form("/doc/999/", {"title": "Design v2"}, ("v2.md", b"# v2"))

    assert response.status_code == 502
    assert stored_files() == []


def test_delete_removes_the_doc_and_its_file(api, stored_files):
    created = create(api)

    response = api.delete(f"/doc/{created['id']}/")

    assert response.status_code == 204
    assert api.get("/doc/").json() == []
    assert stored_files() == []


def test_delete_leaves_other_files_alone(api, stored_files):
    kept = create(api, "Design notes")
    removed = create(api, "Test plan")

    api.delete(f"/doc/{removed['id']}/")

    assert stored_files() == [kept["path"]]


def test_delete_succeeds_when_the_file_is_already_gone(api):
    doc = DocModel.objects.create(title="Imported", path="doc/never-uploaded.md")

    response = api.delete(f"/doc/{doc.id}/")

    assert response.status_code == 204
    assert not DocModel.objects.exists()


def test_delete_of_a_missing_doc_is_a_no_op(api, stored_files):
    kept = create(api)

    response = api.delete("/doc/999/")

    assert response.status_code == 204
    assert stored_files() == [kept["path"]]
