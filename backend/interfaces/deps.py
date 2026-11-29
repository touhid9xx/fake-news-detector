"""DI providers. Read from app.state.container — never construct."""

from fastapi import Request
from redis.asyncio import Redis

from composition.container import Container


def get_container(request: Request) -> Container:
    """Retrieve the container attached by lifespan."""
    return request.app.state.container  # type: ignore[no-any-return]


def get_redis(request: Request) -> Redis:
    """Shorthand for the Redis client from the container."""
    return get_container(request).redis_client
