""""SQLModel mirror of Django schema.

GENERATED FILE - DO NOT EDIT. Regenerate with: python manage.py sqlmodel

    python manage.py generate_sqlmodel doc

Source: Django 6.1.3, database vendor 'postgresql'.
Django migrations own the schema; don't call SQLModel.metadata.create_all().
against the shared database.
"""

import datetime as _dt
from typing import Optional

import sqlalchemy as sa
from sqlmodel import Field, Relationship, SQLModel


def _now() -> _dt.datetime:
    return _dt.datetime.now(_dt.timezone.utc)


class DocModel(SQLModel, table=True):
    """Django model ``doc.DocModel``,"""

    __tablename__ = "doc_docmodel"
    __table_args__ = (
        sa.Index("doc_docmodel_body_id_cb5f3e47", "body_id"),
    )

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
    folder: str = Field(
        default="",
        sa_column=sa.Column("folder", sa.String(255), nullable=False),
    )
    # references api.ApiFileModel, which is not generated
    body_id: int = Field(
        sa_column=sa.Column("body_id", sa.BigInteger(), nullable=False),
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
    version: int = Field(
        default=True,
        sa_column=sa.Column("version", sa.Integer(), nullable=False),
    )


class DocTagModel(SQLModel, table=True):
    """Django model ``doc.DocTagModel``,"""

    __tablename__ = "doc_doctagmodel"
    __table_args__ = (
        sa.Index("doc_doctagmodel_doc_id_50a574a3", "doc_id"),
    )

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
    doc_id: int = Field(
        sa_column=sa.Column(
            "doc_id",
            sa.BigInteger(),
            sa.ForeignKey(
                "doc_docmodel.id",
                name="doc_doctagmodel_doc_id_50a574a3_fk_doc_docmodel_id",
                deferrable=True,
                initially="DEFERRED",
            ),
            nullable=False,
        ),
    )
    tag: str = Field(
        default="",
        sa_column=sa.Column("tag", sa.String(255), nullable=False),
    )

    doc: Optional["DocModel"] = Relationship(
        sa_relationship_kwargs={
            "primaryjoin": "DocTagModel.doc_id == DocModel.id",
            "foreign_keys": "[DocTagModel.doc_id]",
        },
    )
