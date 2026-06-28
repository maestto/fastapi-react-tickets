import os
from collections.abc import Generator
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


@event.listens_for(Engine, "connect")
def _register_unicode_lower(dbapi_conn, _record) -> None:
    # str.lower() понимает Unicode, в отличие от встроенного lower() SQLite.
    dbapi_conn.create_function("pylower", 1, lambda s: s.lower() if s else s)


DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tickets.db")

# Для файловой SQLite создаём каталог, если его ещё нет (нужно для volume).
if DATABASE_URL.startswith("sqlite:///"):
    db_path = DATABASE_URL.removeprefix("sqlite:///")
    if db_path and db_path != ":memory:":
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # нужно для SQLite под uvicorn
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def init_db() -> None:
    # Импорт моделей нужен, чтобы они зарегистрировались в Base.metadata.
    from app import models  # noqa: F401

    Base.metadata.create_all(bind=engine)


def get_session() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
