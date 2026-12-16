"""Minimal FastAPI application for the Stage 0 platform foundation."""

import logging

from fastapi import FastAPI, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError

from app.db.health import check_database_connection

logger = logging.getLogger(__name__)

app = FastAPI(
    title="UG-SafeTrack API",
    version="0.1.0",
    description=(
        "Platform foundation with process liveness and database readiness probes. "
        "Business features are introduced only in approved later milestones."
    ),
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    """Return process liveness without requiring dependent services."""
    return {"status": "ok"}


@app.get("/ready", tags=["health"])
def readiness() -> dict[str, object]:
    """Return readiness only when the configured database accepts a query."""
    try:
        check_database_connection()
    except SQLAlchemyError as exc:
        logger.warning(
            "Database readiness check failed (%s)",
            type(exc).__name__,
        )
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "code": "DATABASE_UNAVAILABLE",
                "message": "Database is not ready.",
            },
        ) from exc

    return {
        "status": "ready",
        "dependencies": {"database": "ok"},
    }
