"""Small synchronous adapter around HTTPX's async ASGI transport."""

from __future__ import annotations

import asyncio
from typing import Any

import httpx

from app.main import app


def request_api(method: str, path: str, **kwargs: Any) -> httpx.Response:
    """Send an in-process ASGI request without Starlette TestClient."""

    async def send_request() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://testserver",
        ) as client:
            return await client.request(method, path, **kwargs)

    return asyncio.run(send_request())
