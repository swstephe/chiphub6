"""Route behaviour with the worker replaced by a stub.

These tests never run a task: the contract function is swapped for one that
returns a canned job, so they cover what the backend itself does with the
request and with each kind of worker outcome.
"""
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest
from rq.results import Result

from shared.contracts import contact
from shared.schemas.contact import ContactSchema, ContactSearchSchema

ADA = ContactSchema(
    id=1,
    name="Ada Lovelace",
    email="ada@example.com",
    created_at=datetime(2026, 11, 29, tzinfo=timezone.utc),
)


@pytest.fixture
def worker(monkeypatch):
    """Replace a contract function; returns the list of calls it received."""

    def replace(function: str, outcome: Result | None):
        """Swap ``contact.<function>`` for a stub whose job ends with ``outcome``."""
        calls = []

        def stub(*args):
            """Record the call and return a canned job."""
            calls.append(args)
            return SimpleNamespace(
                id="job-1", func_name=function, latest_result=lambda timeout: outcome
            )

        monkeypatch.setattr(contact, function, stub)
        return calls

    return replace


def succeeded(value):
    """The worker result of a job that returned ``value``."""
    return Result("job-1", Result.Type.SUCCESSFUL, connection=None, return_value=value)


def failed(exc_string):
    """The worker result of a job that raised, with its traceback text."""
    return Result("job-1", Result.Type.FAILED, connection=None, exc_string=exc_string)


def test_path_parameter_is_passed_to_the_contract(api, worker):
    calls = worker("contact_get", succeeded(ADA))

    api.get("/contact/1/")

    assert calls == [(1,)]


def test_query_string_is_parsed_into_the_search_schema(api, worker):
    calls = worker("contact_list", succeeded([ADA]))

    api.get("/contact/", name="ada")

    assert calls == [(ContactSearchSchema(name="ada"),)]


def test_worker_result_is_serialized_with_camel_case_keys(api, worker):
    worker("contact_get", succeeded(ADA))

    response = api.get("/contact/1/")

    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "name": "Ada Lovelace",
        "email": "ada@example.com",
        "createdAt": "2026-11-29T00:00:00Z",
        "updatedAt": None,
    }


def test_request_body_accepts_camel_case_keys(api, worker):
    calls = worker("contact_create", succeeded(ADA))

    response = api.post("/contact/", {"name": "Ada Lovelace", "email": "ada@example.com"})

    assert response.status_code == 200
    [(body,)] = calls
    assert body.name == "Ada Lovelace"


def test_invalid_body_never_reaches_the_worker(api, worker):
    calls = worker("contact_create", succeeded(ADA))

    response = api.post("/contact/", {"email": "ada@example.com"})

    assert response.status_code == 422
    assert calls == []


def test_worker_failure_becomes_502(api, worker):
    worker("contact_get", failed("Traceback ...\nRuntimeError: simulator crashed"))

    response = api.get("/contact/1/")

    assert response.status_code == 502
    assert response.json() == {"detail": "RuntimeError: simulator crashed"}


def test_worker_timeout_becomes_504(api, worker):
    worker("contact_get", None)

    response = api.get("/contact/1/")

    assert response.status_code == 504
    assert "still running" in response.json()["detail"]
