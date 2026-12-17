"""Small async/sync clients for isolated ASGI contract tests."""

from __future__ import annotations

import asyncio
from typing import Any

import httpx
from fastapi import FastAPI


async def async_request(
    app: FastAPI,
    method: str,
    path: str,
    *,
    headers: dict[str, str] | None = None,
    json_body: dict[str, Any] | None = None,
) -> httpx.Response:
    """Issue one request against an ASGI app without opening a network socket."""
    transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://qa.test",
    ) as client:
        return await client.request(method, path, headers=headers, json=json_body)


def request(
    app: FastAPI,
    method: str,
    path: str,
    *,
    headers: dict[str, str] | None = None,
    json_body: dict[str, Any] | None = None,
) -> httpx.Response:
    """Synchronous wrapper used by ordinary pytest test functions."""

    async def perform() -> httpx.Response:
        return await async_request(
            app,
            method,
            path,
            headers=headers,
            json_body=json_body,
        )

    return asyncio.run(perform())
