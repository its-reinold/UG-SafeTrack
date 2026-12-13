"""Minimal FastAPI application for Stage 0.

Only the liveness endpoint is implemented. Business routes are intentionally
excluded until the project specification and logical data model are reviewed.
"""

from fastapi import FastAPI

app = FastAPI(
    title="UG-SafeTrack API",
    version="0.0.1",
    description="Stage 0 service skeleton; no business features are enabled.",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    """Return process liveness; this endpoint does not check database readiness."""
    return {"status": "ok"}
