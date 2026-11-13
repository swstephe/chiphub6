""""SQLModel mirror of Django schema.

GENERATED FILE - DO NOT EDIT. Regenerate with: python manage.py sqlmodel

    python manage.py generate_sqlmodel todo

Source: Django 6.1.3, database vendor 'postgresql'.
Django migrations own the schema; don't call SQLModel.metadata.create_all().
against the shared database.
"""

import datetime as _dt

import sqlalchemy as sa
from sqlmodel import Field, SQLModel


def _now() -> _dt.datetime:
    return _dt.datetime.now(_dt.timezone.utc)


class ItemModel(SQLModel, table=True):
    """Django model ``todo.ItemModel``,"""

    __tablename__ = "item"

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
    item: str | None = Field(
        default=None,
        sa_column=sa.Column("item", sa.String(255), nullable=True),
    )
    done: bool = Field(
        default=False,
        sa_column=sa.Column("done", sa.Boolean(), nullable=False),
    )
    completed_at: _dt.datetime | None = Field(
        default=None,
        sa_column=sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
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
