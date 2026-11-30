"""RedisCacheAdapter: implements CachePort via redis.asyncio."""

from __future__ import annotations

import json
import logging

import redis.asyncio as redis

from domain.value_objects import Prediction, Verdict

logger = logging.getLogger(__name__)

CACHE_PREFIX = "fn:cache:"


class RedisCacheAdapter:
    """Redis-backed prediction cache. Namespaced keys, TTL-bound."""

    def __init__(self, client: redis.Redis) -> None:
        self._client = client

    def _key(self, fingerprint: str) -> str:
        return f"{CACHE_PREFIX}{fingerprint}"

    async def get(self, fingerprint: str) -> Prediction | None:
        try:
            raw = await self._client.get(self._key(fingerprint))
        except redis.RedisError as e:
            logger.warning("cache_get_failed", extra={"error": str(e)})
            return None

        if raw is None:
            return None

        try:
            data = json.loads(raw)
            return Prediction(
                verdict=Verdict(data["label"]),
                confidence=float(data["confidence"]),
                model_version=str(data["model_version"]),
            )
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            logger.warning("cache_deserialize_failed", extra={"error": str(e)})
            return None

    async def set(self, fingerprint: str, prediction: Prediction, ttl_seconds: int) -> None:
        payload = json.dumps(
            {
                "label": prediction.verdict.value,
                "confidence": prediction.confidence,
                "model_version": prediction.model_version,
            }
        )
        try:
            await self._client.setex(self._key(fingerprint), ttl_seconds, payload)
        except redis.RedisError as e:
            # Cache write failure must not break the response (rule 20)
            logger.warning("cache_set_failed", extra={"error": str(e)})
