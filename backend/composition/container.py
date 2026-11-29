"""Composition root: the ONLY place adapters are instantiated."""

from dataclasses import dataclass

import redis.asyncio as redis

from core.config import Settings
from infrastructure.external.model_registry import ModelRegistry


@dataclass
class Container:
    """Holds all port implementations. Built once at startup."""

    settings: Settings
    redis_client: redis.Redis
    model_registry: ModelRegistry

    async def dispose(self) -> None:
        await self.redis_client.aclose()


async def build_container(settings: Settings) -> Container:
    """Build the object graph. Only called from lifespan."""
    redis_client = redis.from_url(
        settings.redis_url,
        socket_timeout=settings.redis_timeout_seconds,
        decode_responses=True,
    )
    await redis_client.ping()

    registry = ModelRegistry(
        artifacts_dir=settings.model_artifacts_dir,
        expected_version=settings.model_version,
    )
    try:
        registry.load()
    except (FileNotFoundError, ValueError) as e:
        # Fail soft: container still built, readyz reports not_loaded
        # In B3 predictor will raise PredictionError if called without model
        import logging

        logging.getLogger(__name__).warning("model_load_failed", extra={"error": str(e)})

    return Container(settings=settings, redis_client=redis_client, model_registry=registry)
