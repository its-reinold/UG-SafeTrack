"""Reusable synthetic fixtures for GPT-02 contract and regression tests."""

from __future__ import annotations

import pytest
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.core.exceptions import register_exception_handlers
from app.core.request_context import RequestContextMiddleware, get_request_id


class RequiredName(BaseModel):
    """Small request model used only to exercise validation responses."""

    name: str


@pytest.fixture
def isolated_api() -> FastAPI:
    """Build an isolated API with the same middleware and exception handlers."""
    test_app = FastAPI()
    test_app.add_middleware(RequestContextMiddleware)
    register_exception_handlers(test_app)

    @test_app.get("/qa/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @test_app.get("/qa/identity")
    async def identity() -> dict[str, str | None]:
        return {"request_id": get_request_id()}

    @test_app.get("/qa/handled-error")
    async def handled_error() -> None:
        raise HTTPException(status_code=400, detail="synthetic-private-detail")

    @test_app.get("/qa/unhandled-error")
    async def unhandled_error() -> None:
        raise RuntimeError("synthetic-private-exception")

    @test_app.post("/qa/validation")
    async def validation(payload: RequiredName) -> dict[str, str]:
        return {"name": payload.name}

    return test_app


@pytest.fixture
def synthetic_secret() -> str:
    """Provide a fake marker that must never appear in responses or logs."""
    return "GPT02_SYNTHETIC_SECRET_DO_NOT_LEAK_9f41"
