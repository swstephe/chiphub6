"""Base class of every schema that crosses the API or a queue."""

from django.db.models import Manager
from pydantic import BaseModel, ConfigDict, field_validator
from pydantic.alias_generators import to_camel


class Contract(BaseModel):
    """Shared API/schema base.

    Python attributes stay snake_case; JSON may use camelCase aliases.
    Request bodies accept either form via ``populate_by_name``.
    """

    model_config = ConfigDict(
        from_attributes=True,
        extra="forbid",
        alias_generator=to_camel,
        populate_by_name=True,
    )

    @field_validator("*", mode="before")
    @classmethod
    def expand_related(cls, value):
        """Turn a Django related manager (e.g. ``event.attendees``) into the list of its rows."""
        return list(value.all()) if isinstance(value, Manager) else value

