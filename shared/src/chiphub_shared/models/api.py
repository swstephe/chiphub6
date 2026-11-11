""""SQLModel mirror of Django schema.

GENERATED FILE - DO NOT EDIT. Regenerate with: python manage.py sqlmodel

    python manage.py generate_sqlmodel api

Source: Django 6.1.3, database vendor 'postgresql'.
Django migrations own the schema; don't call SQLModel.metadata.create_all().
against the shared database.
"""


import sqlalchemy as sa
from sqlmodel import Field, SQLModel

class ApiFileModel(SQLModel, table=True):
    """Django model ``api.ApiFileModel``,"""

    __tablename__ = "api_file"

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
    file_id: str = Field(
        default="",
        sa_column=sa.Column("file_id", sa.String(64), nullable=False),
    )
    name: str = Field(
        default="",
        sa_column=sa.Column("name", sa.String(64), nullable=False),
    )
    content_type: str = Field(
        default="",
        sa_column=sa.Column("content_type", sa.String(64), nullable=False),
    )
    size: int = Field(
        sa_column=sa.Column("size", sa.Integer(), nullable=False),
    )
    sha256: str = Field(
        default="",
        sa_column=sa.Column("sha256", sa.String(64), nullable=False),
    )
