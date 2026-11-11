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
        sa.Index("message_message_from_id_613a0a3d", "message_from_id"),
        sa.Index("message_body_id_058b916f", "body_id"),
        sa.Index("message_in_reply_to_id_f12f55c2", "in_reply_to_id"),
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
    thread: str = Field(
        default="",
        sa_column=sa.Column("thread", sa.String(255), nullable=False),
    )
    status: str = Field(
        default=True,
        sa_column=sa.Column("status", sa.String(1), nullable=False),
    )
    folder: str = Field(
        default=True,
        sa_column=sa.Column("folder", sa.String(64), nullable=False),
    )
    # references contact.ContactModel, which is not generated
    message_from_id: int = Field(
        sa_column=sa.Column("message_from_id", sa.BigInteger(), nullable=False),
    )
    # references api.ApiFileModel, which is not generated
    body_id: int = Field(
        sa_column=sa.Column("body_id", sa.BigInteger(), nullable=False),
    )
    in_reply_to_id: int | None = Field(
        default=None,
        sa_column=sa.Column(
            "in_reply_to_id",
            sa.BigInteger(),
            sa.ForeignKey(
                "message.id",
                name="message_in_reply_to_id_f12f55c2_fk_message_id",
                deferrable=True,
                initially="DEFERRED",
            ),
            nullable=True,
        ),
    )
    read: bool = Field(
        default=True,
        sa_column=sa.Column("read", sa.Boolean(), nullable=False),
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

    in_reply_to: Optional["MessageModel"] = Relationship(
        sa_relationship_kwargs={
            "primaryjoin": "MessageModel.in_reply_to_id == MessageModel.id",
            "foreign_keys": "[MessageModel.in_reply_to_id]",
            "remote_side": "[MessageModel.id]",
        },
    )


class MessageModelAttachments(SQLModel, table=True):
    """Auto-created many-to-many table of ``message.MessageModel``,"""

    __tablename__ = "message_attachments"
    __table_args__ = (
        sa.Index("message_attachments_messagemodel_id_f0f1b46d", "messagemodel_id"),
        sa.Index("message_attachments_apifilemodel_id_1e93ed5f", "apifilemodel_id"),
        sa.UniqueConstraint(
            "messagemodel_id",
            "apifilemodel_id",
            name="message_attachments_messagemodel_id_apifilem_98e38556_uniq",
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
    messagemodel_id: int = Field(
        sa_column=sa.Column(
            "messagemodel_id",
            sa.BigInteger(),
            sa.ForeignKey(
                "message.id",
                name="message_attachments_messagemodel_id_f0f1b46d_fk_message_id",
                deferrable=True,
                initially="DEFERRED",
            ),
            nullable=False,
        ),
    )
    # references api.ApiFileModel, which is not generated
    apifilemodel_id: int = Field(
        sa_column=sa.Column("apifilemodel_id", sa.BigInteger(), nullable=False),
    )

    messagemodel: Optional["MessageModel"] = Relationship(
        sa_relationship_kwargs={
            "primaryjoin": "MessageModelAttachments.messagemodel_id == MessageModel.id",
            "foreign_keys": "[MessageModelAttachments.messagemodel_id]",
        },
    )


class MessageModelRecipientsBcc(SQLModel, table=True):
    """Auto-created many-to-many table of ``message.MessageModel``,"""

    __tablename__ = "message_recipients_bcc"
    __table_args__ = (
        sa.Index("message_recipients_bcc_messagemodel_id_def6d453", "messagemodel_id"),
        sa.Index("message_recipients_bcc_contactmodel_id_2fd1e9dc", "contactmodel_id"),
        sa.UniqueConstraint(
            "messagemodel_id",
            "contactmodel_id",
            name="message_recipients_bcc_messagemodel_id_contactm_dfc41af7_uniq",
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
    messagemodel_id: int = Field(
        sa_column=sa.Column(
            "messagemodel_id",
            sa.BigInteger(),
            sa.ForeignKey(
                "message.id",
                name="message_recipients_bcc_messagemodel_id_def6d453_fk_message_id",
                deferrable=True,
                initially="DEFERRED",
            ),
            nullable=False,
        ),
    )
    # references contact.ContactModel, which is not generated
    contactmodel_id: int = Field(
        sa_column=sa.Column("contactmodel_id", sa.BigInteger(), nullable=False),
    )

    messagemodel: Optional["MessageModel"] = Relationship(
        sa_relationship_kwargs={
            "primaryjoin": "MessageModelRecipientsBcc.messagemodel_id == MessageModel.id",
            "foreign_keys": "[MessageModelRecipientsBcc.messagemodel_id]",
        },
    )


class MessageModelRecipientsCc(SQLModel, table=True):
    """Auto-created many-to-many table of ``message.MessageModel``,"""

    __tablename__ = "message_recipients_cc"
    __table_args__ = (
        sa.Index("message_recipients_cc_messagemodel_id_530c57d7", "messagemodel_id"),
        sa.Index("message_recipients_cc_contactmodel_id_ec72311b", "contactmodel_id"),
        sa.UniqueConstraint(
            "messagemodel_id",
            "contactmodel_id",
            name="message_recipients_cc_messagemodel_id_contactm_5a6b5ddf_uniq",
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
    messagemodel_id: int = Field(
        sa_column=sa.Column(
            "messagemodel_id",
            sa.BigInteger(),
            sa.ForeignKey(
                "message.id",
                name="message_recipients_cc_messagemodel_id_530c57d7_fk_message_id",
                deferrable=True,
                initially="DEFERRED",
            ),
            nullable=False,
        ),
    )
    # references contact.ContactModel, which is not generated
    contactmodel_id: int = Field(
        sa_column=sa.Column("contactmodel_id", sa.BigInteger(), nullable=False),
    )

    messagemodel: Optional["MessageModel"] = Relationship(
        sa_relationship_kwargs={
            "primaryjoin": "MessageModelRecipientsCc.messagemodel_id == MessageModel.id",
            "foreign_keys": "[MessageModelRecipientsCc.messagemodel_id]",
        },
    )


class MessageModelRecipientsTo(SQLModel, table=True):
    """Auto-created many-to-many table of ``message.MessageModel``,"""

    __tablename__ = "message_recipients_to"
    __table_args__ = (
        sa.Index("message_recipients_to_messagemodel_id_8da23479", "messagemodel_id"),
        sa.Index("message_recipients_to_contactmodel_id_ef7d2868", "contactmodel_id"),
        sa.UniqueConstraint(
            "messagemodel_id",
            "contactmodel_id",
            name="message_recipients_to_messagemodel_id_contactm_3fa9652c_uniq",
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
    messagemodel_id: int = Field(
        sa_column=sa.Column(
            "messagemodel_id",
            sa.BigInteger(),
            sa.ForeignKey(
                "message.id",
                name="message_recipients_to_messagemodel_id_8da23479_fk_message_id",
                deferrable=True,
                initially="DEFERRED",
            ),
            nullable=False,
        ),
    )
    # references contact.ContactModel, which is not generated
    contactmodel_id: int = Field(
        sa_column=sa.Column("contactmodel_id", sa.BigInteger(), nullable=False),
    )

    messagemodel: Optional["MessageModel"] = Relationship(
        sa_relationship_kwargs={
            "primaryjoin": "MessageModelRecipientsTo.messagemodel_id == MessageModel.id",
            "foreign_keys": "[MessageModelRecipientsTo.messagemodel_id]",
        },
    )


class MessageThreadModel(SQLModel, table=True):
    """Django model ``message.MessageThreadModel``,"""

    __tablename__ = "message_thread"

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
