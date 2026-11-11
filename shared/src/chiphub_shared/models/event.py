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

    __tablename__ = "calendar_event"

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
    start: _dt.datetime | None = Field(
        default=None,
        sa_column=sa.Column("start", sa.DateTime(timezone=True), nullable=True),
    )
    end: _dt.datetime | None = Field(
        default=None,
        sa_column=sa.Column("end", sa.DateTime(timezone=True), nullable=True),
    )
    all_day: bool = Field(
        default=True,
        sa_column=sa.Column("all_day", sa.Boolean(), nullable=False),
    )
    timezone: str | None = Field(
        default=None,
        sa_column=sa.Column("timezone", sa.String(255), nullable=True),
    )
    location: str | None = Field(
        default=None,
        sa_column=sa.Column("location", sa.String(255), nullable=True),
    )
    description: str | None = Field(
        default=None,
        sa_column=sa.Column("description", sa.Text(), nullable=True),
    )
    recurrence: str | None = Field(
        default=None,
        sa_column=sa.Column("recurrence", sa.String(255), nullable=True),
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

    __tablename__ = "calendar_event_attendee"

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
    email: str = Field(
        default="",
        sa_column=sa.Column("email", sa.String(255), nullable=False),
    )
    status: str = Field(
        default=True,
        sa_column=sa.Column("status", sa.String(1), nullable=False),
    )


class EventAttendeeModelEvents(SQLModel, table=True):
    """Auto-created many-to-many table of ``event.EventAttendeeModel``,"""

    __tablename__ = "calendar_event_attendee_events"
    __table_args__ = (
        sa.Index(
            "calendar_event_attendee_events_eventattendeemodel_id_76bd68da",
            "eventattendeemodel_id",
        ),
        sa.Index(
            "calendar_event_attendee_events_eventmodel_id_9131cd44",
            "eventmodel_id",
        ),
        sa.UniqueConstraint(
            "eventattendeemodel_id",
            "eventmodel_id",
            name="calendar_event_attendee__eventattendeemodel_id_ev_574f4f05_uniq",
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
    eventattendeemodel_id: int = Field(
        sa_column=sa.Column(
            "eventattendeemodel_id",
            sa.BigInteger(),
            sa.ForeignKey(
                "calendar_event_attendee.id",
                name="calendar_event_atten_eventattendeemodel_i_76bd68da_fk_calendar_",
                deferrable=True,
                initially="DEFERRED",
            ),
            nullable=False,
        ),
    )
    eventmodel_id: int = Field(
        sa_column=sa.Column(
            "eventmodel_id",
            sa.BigInteger(),
            sa.ForeignKey(
                "calendar_event.id",
                name="calendar_event_atten_eventmodel_id_9131cd44_fk_calendar_",
                deferrable=True,
                initially="DEFERRED",
            ),
            nullable=False,
        ),
    )

    eventattendeemodel: Optional["EventAttendeeModel"] = Relationship(
        sa_relationship_kwargs={
            "primaryjoin": "EventAttendeeModelEvents.eventattendeemodel_id == EventAttendeeModel.id",
            "foreign_keys": "[EventAttendeeModelEvents.eventattendeemodel_id]",
        },
    )
    eventmodel: Optional["EventModel"] = Relationship(
        sa_relationship_kwargs={
            "primaryjoin": "EventAttendeeModelEvents.eventmodel_id == EventModel.id",
            "foreign_keys": "[EventAttendeeModelEvents.eventmodel_id]",
        },
    )


class EventReminderModel(SQLModel, table=True):
    """Django model ``event.EventReminderModel``,"""

    __tablename__ = "calendar_event_reminder"
    __table_args__ = (
        sa.Index("calendar_event_reminder_event_id_d885fd9e", "event_id"),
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
                "calendar_event.id",
                name="calendar_event_reminder_event_id_d885fd9e_fk_calendar_event_id",
                deferrable=True,
                initially="DEFERRED",
            ),
            nullable=False,
        ),
    )
    minutes_before: int | None = Field(
        default=True,
        sa_column=sa.Column("minutes_before", sa.Integer(), nullable=True),
    )

    event: Optional["EventModel"] = Relationship(
        sa_relationship_kwargs={
            "primaryjoin": "EventReminderModel.event_id == EventModel.id",
            "foreign_keys": "[EventReminderModel.event_id]",
        },
    )
