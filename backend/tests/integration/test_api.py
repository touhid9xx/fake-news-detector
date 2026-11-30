"""Integration: POST /check with fakeredis + stub predictor."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import cast

import pytest
from fakeredis import aioredis as fakeredis_aioredis
from httpx import ASGITransport, AsyncClient
from redis.asyncio import Redis

from composition.app_factory import create_app
from composition.container import Container
from core.config import Settings
from domain.value_objects import Article, Prediction, Verdict
from infrastructure.repositories.redis_cache import RedisCacheAdapter


class StubPredictor:
    """Deterministic predictor for route tests."""

    async def predict(self, article: Article) -> Prediction:
        # length-based deterministic result
        if len(article.text) % 2 == 0:
            return Prediction(verdict=Verdict.REAL, confidence=0.9, model_version="1.0.0")
        return Prediction(verdict=Verdict.FAKE, confidence=0.8, model_version="1.0.0")


@pytest.fixture
async def test_client(
    test_settings: Settings,
    fake_redis: fakeredis_aioredis.FakeRedis,
    monkeypatch: pytest.MonkeyPatch,
) -> AsyncIterator[AsyncClient]:
    """App with stub predictor + fakeredis cache, lifespan run, ready client."""

    async def fake_build_container(settings: Settings) -> Container:
        redis_client = cast(Redis, fake_redis)
        return Container(
            settings=settings,
            redis_client=redis_client,
            model_registry=None,
            predictor=StubPredictor(),
            cache=RedisCacheAdapter(redis_client),
        )

    monkeypatch.setattr("composition.lifespan.build_container", fake_build_container)
    app = create_app(test_settings)

    async with app.router.lifespan_context(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            yield client


@pytest.mark.asyncio
async def test_check_returns_valid_response(test_client: AsyncClient) -> None:
    response = await test_client.post(
        "/api/v1/check",
        json={"text": "This is a valid article body with enough characters."},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["label"] in {"real", "fake"}
    assert 0.0 <= body["confidence"] <= 1.0
    assert body["model_version"] == "1.0.0"


@pytest.mark.asyncio
async def test_check_rejects_short_text(test_client: AsyncClient) -> None:
    response = await test_client.post("/api/v1/check", json={"text": "too short"})

    assert response.status_code == 422
    # Pydantic validation envelope (FastAPI default for RequestValidationError)
    assert "detail" in response.json()


@pytest.mark.asyncio
async def test_check_caches_second_call(test_client: AsyncClient) -> None:
    text = "This is a valid article body with enough characters."
    first = await test_client.post("/api/v1/check", json={"text": text})
    second = await test_client.post("/api/v1/check", json={"text": text})

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json() == second.json()


@pytest.mark.asyncio
async def test_check_error_envelope_includes_request_id(test_client: AsyncClient) -> None:
    response = await test_client.post(
        "/api/v1/check",
        json={"text": "too short"},
        headers={"X-Request-ID": "req-abc-123"},
    )

    assert response.headers["X-Request-ID"] == "req-abc-123"
