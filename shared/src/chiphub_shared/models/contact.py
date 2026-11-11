""""SQLModel mirror of Django schema.

GENERATED FILE - DO NOT EDIT. Regenerate with: python manage.py sqlmodel

    python manage.py generate_sqlmodel contact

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


class ContactModel(SQLModel, table=True):
    """Django model ``contact.ContactModel``,"""

    __tablename__ = "contact"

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
    company: str | None = Field(
        default=None,
        sa_column=sa.Column("company", sa.String(255), nullable=True),
    )
    notes: str | None = Field(
        default=None,
        sa_column=sa.Column("notes", sa.Text(), nullable=True),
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


class ContactEmailModel(SQLModel, table=True):
    """Django model ``contact.ContactEmailModel``,"""

    __tablename__ = "contact_email"
    __table_args__ = (
        sa.Index("contact_email_contact_id_0d86b5b5", "contact_id"),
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
    contact_id: int = Field(
        sa_column=sa.Column(
            "contact_id",
            sa.BigInteger(),
            sa.ForeignKey(
                "contact.id",
                name="contact_email_contact_id_0d86b5b5_fk_contact_id",
                deferrable=True,
                initially="DEFERRED",
            ),
            nullable=False,
        ),
    )
    address: str = Field(
        default="",
        sa_column=sa.Column("address", sa.String(255), nullable=False),
    )
    label: str | None = Field(
        default=None,
        sa_column=sa.Column("label", sa.String(64), nullable=True),
    )

    contact: Optional["ContactModel"] = Relationship(
        sa_relationship_kwargs={
            "primaryjoin": "ContactEmailModel.contact_id == ContactModel.id",
            "foreign_keys": "[ContactEmailModel.contact_id]",
        },
    )


class ContactNameModel(SQLModel, table=True):
    """Django model ``contact.ContactNameModel``,"""

    __tablename__ = "contact_name"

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
    contact_id: int = Field(
        sa_column=sa.Column(
            "contact_id",
            sa.BigInteger(),
            sa.ForeignKey(
                "contact.id",
                name="contact_name_contact_id_25977bae_fk_contact_id",
                deferrable=True,
                initially="DEFERRED",
            ),
            nullable=False,
            unique=True,
        ),
    )
    given: str | None = Field(
        default=None,
        sa_column=sa.Column("given", sa.String(255), nullable=True),
    )
    family: str | None = Field(
        default=None,
        sa_column=sa.Column("family", sa.String(255), nullable=True),
    )

    contact: Optional["ContactModel"] = Relationship(
        sa_relationship_kwargs={
            "primaryjoin": "ContactNameModel.contact_id == ContactModel.id",
            "foreign_keys": "[ContactNameModel.contact_id]",
        },
    )


class ContactPhoneModel(SQLModel, table=True):
    """Django model ``contact.ContactPhoneModel``,"""

    __tablename__ = "contact_phone"
    __table_args__ = (
        sa.Index("contact_phone_contact_id_569719fc", "contact_id"),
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
    contact_id: int = Field(
        sa_column=sa.Column(
            "contact_id",
            sa.BigInteger(),
            sa.ForeignKey(
                "contact.id",
                name="contact_phone_contact_id_569719fc_fk_contact_id",
                deferrable=True,
                initially="DEFERRED",
            ),
            nullable=False,
        ),
    )
    number: str | None = Field(
        default=None,
        sa_column=sa.Column("number", sa.String(255), nullable=True),
    )
    label: str | None = Field(
        default=None,
        sa_column=sa.Column("label", sa.String(64), nullable=True),
    )

    contact: Optional["ContactModel"] = Relationship(
        sa_relationship_kwargs={
            "primaryjoin": "ContactPhoneModel.contact_id == ContactModel.id",
            "foreign_keys": "[ContactPhoneModel.contact_id]",
        },
    )


class ContactTagModel(SQLModel, table=True):
    """Django model ``contact.ContactTagModel``,"""

    __tablename__ = "contact_tag"
    __table_args__ = (
        sa.Index("contact_tag_contact_id_f6b9f502", "contact_id"),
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
    contact_id: int = Field(
        sa_column=sa.Column(
            "contact_id",
            sa.BigInteger(),
            sa.ForeignKey(
                "contact.id",
                name="contact_tag_contact_id_f6b9f502_fk_contact_id",
                deferrable=True,
                initially="DEFERRED",
            ),
            nullable=False,
        ),
    )
    tag: str | None = Field(
        default=None,
        sa_column=sa.Column("tag", sa.String(64), nullable=True),
    )

    contact: Optional["ContactModel"] = Relationship(
        sa_relationship_kwargs={
            "primaryjoin": "ContactTagModel.contact_id == ContactModel.id",
            "foreign_keys": "[ContactTagModel.contact_id]",
        },
    )
