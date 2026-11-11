""""SQLModel mirror of Django schema.

GENERATED FILE - DO NOT EDIT. Regenerate with: python manage.py sqlmodel

    python manage.py generate_sqlmodel todo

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


class TodoModel(SQLModel, table=True):
    """Django model ``todo.TodoModel``,"""

    __tablename__ = "todo"
    __table_args__ = (
        sa.Index("todo_todo_list_id_67606bb3", "todo_list_id"),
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
    notes: str | None = Field(
        default=None,
        sa_column=sa.Column("notes", sa.Text(), nullable=True),
    )
    done: bool = Field(
        default=True,
        sa_column=sa.Column("done", sa.Boolean(), nullable=False),
    )
    completed_at: _dt.datetime | None = Field(
        default=None,
        sa_column=sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
    )
    due: _dt.date | None = Field(
        default=None,
        sa_column=sa.Column("due", sa.Date(), nullable=True),
    )
    priority: str = Field(
        default=True,
        sa_column=sa.Column("priority", sa.String(1), nullable=False),
    )
    todo_list_id: int | None = Field(
        default=None,
        sa_column=sa.Column(
            "todo_list_id",
            sa.BigInteger(),
            sa.ForeignKey(
                "todo_list.id",
                name="todo_todo_list_id_67606bb3_fk_todo_list_id",
                deferrable=True,
                initially="DEFERRED",
            ),
            nullable=True,
        ),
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

    todo_list: Optional["TodoListModel"] = Relationship(
        sa_relationship_kwargs={
            "primaryjoin": "TodoModel.todo_list_id == TodoListModel.id",
            "foreign_keys": "[TodoModel.todo_list_id]",
        },
    )


class TodoListModel(SQLModel, table=True):
    """Django model ``todo.TodoListModel``,"""

    __tablename__ = "todo_list"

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
