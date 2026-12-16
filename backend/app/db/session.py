"""Synchronous SQLAlchemy engine and request-scoped session dependency."""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import get_settings

_settings = get_settings()
_database_url = _settings.database_url.get_secret_value()
_parsed_url = make_url(_database_url)
_engine_options: dict[str, object] = {"pool_pre_ping": True}

if _parsed_url.get_backend_name() == "sqlite":
    _engine_options["connect_args"] = {"check_same_thread": False}
    if _parsed_url.database in (None, "", ":memory:"):
        _engine_options["poolclass"] = StaticPool

engine = create_engine(_database_url, **_engine_options)
SessionLocal = sessionmaker(
    bind=engine,
    class_=Session,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    """Yield one synchronous session per request and always close it.

    This dependency never commits implicitly. Multi-step use cases own their
    explicit transaction boundaries in the application service layer.
    """
    database = SessionLocal()
    try:
        yield database
    finally:
        database.close()
