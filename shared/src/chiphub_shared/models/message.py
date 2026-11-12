""""SQLModel mirror of Django schema.

GENERATED FILE - DO NOT EDIT. Regenerate with: python manage.py sqlmodel

    python manage.py generate_sqlmodel message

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


class MessageModel(SQLModel, table=True):
    """Django model ``message.MessageModel``,"""

    __tablename__ = "message"
    __table_args__ = (
        sa.Index("message_sender_id_a2a2e825", "sender_id"),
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
    path: str = Field(
        default="",
        sa_column=sa.Column("path", sa.String(255), nullable=False),
    )
    # references contact.ContactModel, which is not generated
    sender_id: int = Field(
        sa_column=sa.Column("sender_id", sa.BigInteger(), nullable=False),
    )
    sent: bool = Field(
        default=True,
        sa_column=sa.Column("sent", sa.Boolean(), nullable=False),
    )
    sent_at: _dt.datetime | None = Field(
        default=None,
        sa_column=sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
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


class MessageRecipientModel(SQLModel, table=True):
    """Django model ``message.MessageRecipientModel``,"""

    __tablename__ = "message_recipient"
    __table_args__ = (
        sa.Index("message_recipient_message_id_5b063b4a", "message_id"),
        sa.Index("message_recipient_contact_id_286433b4", "contact_id"),
        sa.UniqueConstraint(
            "message_id",
            "contact_id",
            name="unique_message_recipient",
        ),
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
    message_id: int = Field(
        sa_column=sa.Column(
            "message_id",
            sa.BigInteger(),
            sa.ForeignKey(
                "message.id",
                name="message_recipient_message_id_5b063b4a_fk_message_id",
                deferrable=True,
                initially="DEFERRED",
            ),
            nullable=False,
        ),
    )
    # references contact.ContactModel, which is not generated
    contact_id: int = Field(
        sa_column=sa.Column("contact_id", sa.BigInteger(), nullable=False),
    )
    kind: str = Field(
        default="",
        sa_column=sa.Column("kind", sa.String(3), nullable=False),
    )

    message: Optional["MessageModel"] = Relationship(
        sa_relationship_kwargs={
            "primaryjoin": "MessageRecipientModel.message_id == MessageModel.id",
            "foreign_keys": "[MessageRecipientModel.message_id]",
        },
    )
