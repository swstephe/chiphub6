""""SQLModel mirror of Django schema.

GENERATED FILE - DO NOT EDIT. Regenerate with: python manage.py sqlmodel

    python manage.py generate_sqlmodel doc

Source: Django 6.1.3, database vendor 'postgresql'.
Django migrations own the schema; don't call SQLModel.metadata.create_all().
against the shared database.
"""

import datetime as _dt

import sqlalchemy as sa
from sqlmodel import Field, SQLModel


def _now() -> _dt.datetime:
    return _dt.datetime.now(_dt.timezone.utc)


class DocModel(SQLModel, table=True):
    """Django model ``doc.DocModel``,"""

    __tablename__ = "doc_docmodel"

    id: int | None = Field(
        default=None,
        sa_column=sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(),
            primary_key=True,
            autoincrement=True,
        ),
    )
    title: str = Field(
        default="",
        sa_column=sa.Column("title", sa.String(255), nullable=False),
    )
    path: str = Field(
        default="",
        sa_column=sa.Column("path", sa.String(255), nullable=False),
    )
    created_at: _dt.datetime = Field(
        default_factory=_now,
        sa_column=sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    updated_at: _dt.datetime = Field(
        default_factory=_now,
        sa_column=sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            onupdate=_now,
        ),
    )
