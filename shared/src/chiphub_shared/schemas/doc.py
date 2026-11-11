from datetime import datetime

from pydantic import Field

from chiphub_shared.schemas.base import ApiFileSchema, Contract


class DocSchema(Contract):
    id: int
    title: str
    folder: str
    tags: list[str] = Field(default_factory=list)
    body: ApiFileSchema
    created_at: datetime
    updated_at: datetime
    version: int


class DocCreateSchema(Contract):
    title: str
    folder: str
    tags: list[str] = Field(default_factory=list)
    body: ApiFileSchema


class DocListFilterSchema(Contract):
    folder: str | None = None
    tag: str | None = None
    query: str | None = None


class DocListSchema(Contract):
    filter: DocListFilterSchema | None = None
    limit: int | None = None


class DocUpdateSchema(Contract):
    title: str | None = None
    folder: str | None = None
    tags: list[str] | None = None
    body: ApiFileSchema | None = None


class DocVersionSchema(Contract):
    limit: int | None = None
