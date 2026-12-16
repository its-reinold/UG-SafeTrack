"""Database dependency checks used by runtime readiness probes."""

from sqlalchemy import text

from app.db.session import engine


def check_database_connection() -> None:
    """Execute a lightweight query to verify database connectivity.

    This check deliberately does not inspect or mutate application data.
    """
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
