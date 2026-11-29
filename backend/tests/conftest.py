"""Shared fixtures for unit and integration tests."""

from __future__ import annotations

from collections.abc import AsyncIterator
from unittest.mock import Mock

import pytest
import pytest_asyncio
from fakeredis import aioredis as fakeredis_aioredis
from httpx import ASGITransport, AsyncClient

from composition.app_factory import create_app
from composition.container import Container
from core.config import Settings


@pytest.fixture
def test_settings() -> Settings:
    """Settings for tests. No real I/O used by fixtures."""
    return Settings(
        environment="test",
        redis_url="redis://localhost:6389/0",
        redis_results_url="redis://localhost:6389/1",
        redis_timeout_seconds=0.5,
        cache_ttl_seconds=60,
        model_artifacts_dir="artifacts",
        model_version="test",
        api_host="127.0.0.1",
        api_port=8080,
        log_level="WARNING",
        log_format="console",
        cors_origins="",
        async_length_threshold=5005,
        celery_broker_url="redis://localhost:6389/0",
        celery_result_backend="redis://localhost:6389/1",
    )


@pytest_asyncio.fixture
async def fake_redis() -> AsyncIterator[fakeredis_aioredis.FakeRedis]:
    """In-memory Redis for tests."""
    client = fakeredis_aioredis.FakeRedis(decode_responses=True)
    yield client
    await client.aclose()


@pytest.fixture
async def test_container(
    test_settings: Settings, fake_redis: fakeredis_aioredis.FakeRedis
) -> Container:
    """Container wired to fakeredis — used by route tests."""
    return Container(
        settings=test_settings,
        redis_client=fake_redis,
        model_registry=Mock(),
        predictor=Mock(),
    )


@pytest_asyncio.fixture
async def async_client(
    test_settings: Settings, test_container: Container
) -> AsyncIterator[AsyncClient]:
    """App with lifespan run and container overridden with fakes."""
    app = create_app(test_settings)

    async with app.router.lifespan_context(app):
        # Replace the real container that lifespan built with the fake one.
        app.state.container = test_container

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            yield client
