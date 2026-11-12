""""SQLModel mirror of Django schema.

GENERATED FILE - DO NOT EDIT. Regenerate with: python manage.py sqlmodel

    python manage.py generate_sqlmodel event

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


class EventModel(SQLModel, table=True):
    """Django model ``event.EventModel``,"""

    __tablename__ = "event"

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
    description: str | None = Field(
        default=None,
        sa_column=sa.Column("description", sa.String(255), nullable=True),
    )
    start: _dt.datetime | None = Field(
        default=None,
        sa_column=sa.Column("start", sa.DateTime(timezone=True), nullable=True),
    )
    end: _dt.datetime | None = Field(
        default=None,
        sa_column=sa.Column("end", sa.DateTime(timezone=True), nullable=True),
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


class EventAttendeeModel(SQLModel, table=True):
    """Django model ``event.EventAttendeeModel``,"""

    __tablename__ = "event_attendee"
    __table_args__ = (
        sa.Index("event_attendee_event_id_00b2aa16", "event_id"),
        sa.Index("event_attendee_contact_id_06af3d96", "contact_id"),
        sa.UniqueConstraint("event_id", "contact_id", name="unique_event_contact"),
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
    event_id: int = Field(
        sa_column=sa.Column(
            "event_id",
            sa.BigInteger(),
            sa.ForeignKey(
                "event.id",
                name="event_attendee_event_id_00b2aa16_fk_event_id",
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
    status: str = Field(
        default=True,
        sa_column=sa.Column("status", sa.String(1), nullable=False),
    )

    event: Optional["EventModel"] = Relationship(
        sa_relationship_kwargs={
            "primaryjoin": "EventAttendeeModel.event_id == EventModel.id",
            "foreign_keys": "[EventAttendeeModel.event_id]",
        },
    )


class EventModelAttendees(SQLModel, table=True):
    """Auto-created many-to-many table of ``event.EventModel``,"""

    __tablename__ = "event_attendees"
    __table_args__ = (
        sa.Index("event_attendees_eventmodel_id_05df58e3", "eventmodel_id"),
        sa.Index("event_attendees_contactmodel_id_d991b488", "contactmodel_id"),
        sa.UniqueConstraint(
            "eventmodel_id",
            "contactmodel_id",
            name="event_attendees_eventmodel_id_contactmodel_id_04c58452_uniq",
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
    eventmodel_id: int = Field(
        sa_column=sa.Column(
            "eventmodel_id",
            sa.BigInteger(),
            sa.ForeignKey(
                "event.id",
                name="event_attendees_eventmodel_id_05df58e3_fk_event_id",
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

    eventmodel: Optional["EventModel"] = Relationship(
        sa_relationship_kwargs={
            "primaryjoin": "EventModelAttendees.eventmodel_id == EventModel.id",
            "foreign_keys": "[EventModelAttendees.eventmodel_id]",
        },
    )
