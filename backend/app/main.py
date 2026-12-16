"""UG-SafeTrack FastAPI application and infrastructure health probes."""

import logging
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging
from app.core.request_context import RequestContextMiddleware
from app.db.session import get_db

settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="UG-SafeTrack API",
    version="0.1.0",
    description=(
        "Platform foundation with process liveness and database readiness probes. "
        "Business capabilities are introduced only after their approval gates."
    ),
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)
app.add_middleware(RequestContextMiddleware)
register_exception_handlers(app)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    """Report process liveness without checking dependent services."""
    return {"status": "ok"}


@app.get("/ready", tags=["health"])
def readiness(database: Annotated[Session, Depends(get_db)]) -> dict[str, object]:
    """Report readiness only after the configured database executes a query."""
    try:
        database.execute(text("SELECT 1")).scalar_one()
    except SQLAlchemyError as exc:
        logger.warning(
            "database_readiness_failed",
            extra={
                "event_name": "database_readiness_failed",
                "exception_type": type(exc).__name__,
            },
        )
        raise HTTPException(
            status_code=503,
            detail={
                "code": "DATABASE_UNAVAILABLE",
                "message": "Database is not ready.",
            },
        ) from exc

    return {"status": "ready", "dependencies": {"database": "ok"}}
