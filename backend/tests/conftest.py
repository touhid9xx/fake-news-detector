"""Shared fixtures for unit and integration tests."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import cast

import pytest
import pytest_asyncio
from fakeredis import aioredis as fakeredis_aioredis
from httpx import ASGITransport, AsyncClient
from redis.asyncio import Redis

from composition.app_factory import create_app
from composition.container import Container
from core.config import Settings
from domain.value_objects import Article, Prediction, Verdict
from infrastructure.external.model_registry import ModelRegistry
from infrastructure.repositories.redis_cache import RedisCacheAdapter


class _StubPredictor:
    """Minimal PredictorPort conformance for health/route smoke tests."""

    async def predict(self, article: Article) -> Prediction:
        return Prediction(verdict=Verdict.REAL, confidence=0.5, model_version="test")


class _StubModelRegistry:
    """Reports loaded without touching artifacts."""

    def is_loaded(self) -> bool:
        return True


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
def test_container(
    test_settings: Settings,
    fake_redis: fakeredis_aioredis.FakeRedis,
) -> Container:
    """Container wired to fakeredis — used by route tests."""
    redis_client = cast(Redis, fake_redis)
    return Container(
        settings=test_settings,
        redis_client=redis_client,
        model_registry=cast(ModelRegistry, _StubModelRegistry()),
        predictor=_StubPredictor(),
        cache=RedisCacheAdapter(redis_client),
    )


@pytest_asyncio.fixture
async def async_client(
    test_settings: Settings,
    test_container: Container,
    monkeypatch: pytest.MonkeyPatch,
) -> AsyncIterator[AsyncClient]:
    """App with lifespan run and container overridden with fakes."""

    async def fake_build_container(settings: Settings) -> Container:
        return test_container

    monkeypatch.setattr("composition.lifespan.build_container", fake_build_container)

    app = create_app(test_settings)

    async with app.router.lifespan_context(app):
        app.state.container = test_container

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            yield client
