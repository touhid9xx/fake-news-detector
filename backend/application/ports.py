"""Application ports. No infrastructure imports."""

from __future__ import annotations

from typing import Any, Protocol

from domain.value_objects import Article, Prediction


class ModelRegistryPort(Protocol):
    def get(self) -> tuple[Any, dict[str, int], dict[str, Any]]: ...
    def is_loaded(self) -> bool: ...


class PredictorPort(Protocol):
    async def predict(self, article: Article) -> Prediction: ...


class CachePort(Protocol):
    """Caches predictions by article fingerprint."""

    async def get(self, fingerprint: str) -> Prediction | None:
        """Return cached prediction or None on miss."""
        ...

    async def set(self, fingerprint: str, prediction: Prediction, ttl_seconds: int) -> None:
        """Store prediction. Failures are logged but not raised."""
        ...
