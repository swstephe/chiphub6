from pydantic import BaseModel, ConfigDict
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
