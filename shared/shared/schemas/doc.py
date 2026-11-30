"""Schemas of the doc service."""

from datetime import datetime

from shared.schemas.base import Contract


class DocSchema(Contract):
    """A stored doc. ``path`` locates its file in the object store."""

    id: int
    title: str
    path: str
    created_at: datetime
    updated_at: datetime


class DocCreateSchema(Contract):
    """The fields needed to create a doc; its file is sent alongside."""

    title: str


class DocSearchSchema(Contract):
    """List filter: docs whose title contains the given text."""

    title: str | None = None


class DocUpdateSchema(Contract):
    """New values for a doc."""

    title: str
