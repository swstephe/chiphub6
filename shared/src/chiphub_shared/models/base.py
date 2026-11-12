from sqlmodel import Session, create_engine

from chiphub_shared.config import POSTGRES_URL

engine = create_engine(POSTGRES_URL, echo=True)


def db():
    with Session(engine) as session:
        yield session
