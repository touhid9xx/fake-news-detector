"""Health endpoint behavior tests."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_healthz_returns_ok(async_client: AsyncClient) -> None:
    response = await async_client.get("/api/v1/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_readyz_returns_ok_with_fakeredis(async_client: AsyncClient) -> None:
    response = await async_client.get("/api/v1/readyz")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["redis"] == "ok"
    assert "request_id" in body


@pytest.mark.asyncio
async def test_request_id_header_propagated(async_client: AsyncClient) -> None:
    response = await async_client.get("/api/v1/healthz", headers={"X-Request-ID": "test-123"})
    assert response.headers["X-Request-ID"] == "test-123"


@pytest.mark.asyncio
async def test_request_id_generated_when_absent(async_client: AsyncClient) -> None:
    response = await async_client.get("/api/v1/healthz")
    assert "X-Request-ID" in response.headers
    assert len(response.headers["X-Request-ID"]) == 36
