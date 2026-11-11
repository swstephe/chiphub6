import os

from sqlmodel import Session, create_engine

POSTGRES_USER = os.environ.get("POSTGRES_USER", "chiphub")
POSTGRES_PASSWORD = os.environ.get("POSTGRES_PASSWORD", "chiphub")
POSTGRES_PORT = os.environ.get("POSTGRES_PORT", "5432")
POSTGRES_DB = os.environ.get("POSTGRES_DB", "chiphub")
POSTGRES_URL = os.environ.get(
    "POSTGRES_URL",
    "".join((
        "postgresql://",
        POSTGRES_USER,
        "@",
        POSTGRES_PASSWORD,
        ":",
        POSTGRES_PORT,
        "/",
        POSTGRES_DB
    ))
)

engine = create_engine(POSTGRES_URL, echo=True)


def db():
    with Session(engine) as session:
        yield session
