"""URL configuration for backend project."""

from django.contrib import admin
from django.urls import include, path

from backend.api import api

urlpatterns = [
    path("admin/", admin.site.urls),
    path("django-rq/", include("django_rq.urls")),
    path("api/", api.urls),
]
