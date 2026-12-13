"""SQLAlchemy declarative base for future reviewed models."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for application ORM models."""
