"""The Django admin lists the models of every service and requires a login."""

import pytest
from django.apps import apps
from django.conf import settings
from django.contrib import admin
from django.urls import reverse

SERVICE_MODELS = [
    model for name in settings.SERVICES for model in apps.get_app_config(name).get_models()
]


def test_every_service_has_models():
    assert {model._meta.app_label for model in SERVICE_MODELS} == set(settings.SERVICES)


@pytest.mark.parametrize("model", SERVICE_MODELS, ids=lambda model: model._meta.label)
def test_shared_model_is_listed_in_admin(admin_client, model):
    assert admin.site.is_registered(model)

    url = reverse(f"admin:{model._meta.app_label}_{model._meta.model_name}_changelist")
    response = admin_client.get(url)

    assert response.status_code == 200


def test_admin_requires_login(client):
    response = client.get("/admin/contact/contactmodel/")

    assert response.status_code == 302
    assert "/admin/login/" in response["Location"]
