from contextlib import contextmanager
from collections.abc import Generator

from sqlmodel import Session, create_engine

from chiphub_shared.config import POSTGRES_URL

engine = create_engine(POSTGRES_URL, echo=True)


@contextmanager
def db() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
