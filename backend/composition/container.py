"""Composition root: the ONLY place adapters are instantiated."""

from dataclasses import dataclass

import redis.asyncio as redis

from core.config import Settings


@dataclass
class Container:
    """Holds all port implementations. Built once at startup."""

    settings: Settings
    redis_client: redis.Redis

    async def dispose(self) -> None:
        """Gracefully close Redis connection on shutdown."""
        await self.redis_client.aclose()


async def build_container(settings: Settings) -> Container:
    """Build the object graph. Only called from lifespan.

    Does NOT ping Redis — liveness is /readyz's job (spec §25).
    """
    redis_client = redis.from_url(
        settings.redis_url,
        socket_timeout=settings.redis_timeout_seconds,
        decode_responses=True,
    )
    return Container(settings=settings, redis_client=redis_client)
