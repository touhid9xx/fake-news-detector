"""Use case: classify a single article with cache-through."""

from __future__ import annotations

import logging

from application.ports import CachePort, PredictorPort
from domain.value_objects import Article, Prediction

logger = logging.getLogger(__name__)


class ClassifyArticleUseCase:
    """Orchestrates cache lookup + prediction. No I/O, no framework imports."""

    def __init__(
        self,
        predictor: PredictorPort,
        cache: CachePort,
        cache_ttl_seconds: int = 3600,
    ) -> None:
        self._predictor = predictor
        self._cache = cache
        self._cache_ttl_seconds = cache_ttl_seconds

    async def execute(self, article: Article) -> Prediction:
        fingerprint = article.fingerprint

        cached = await self._cache.get(fingerprint)
        if cached is not None:
            logger.info(
                "classify_article_cache_hit",
                extra={"fingerprint": fingerprint},
            )
            return cached

        logger.info(
            "classify_article_cache_miss",
            extra={"fingerprint": fingerprint, "length": len(article.text)},
        )
        prediction = await self._predictor.predict(article)

        # Only successful predictions are cached (rule 20)
        await self._cache.set(fingerprint, prediction, self._cache_ttl_seconds)

        logger.info(
            "classify_article_completed",
            extra={
                "fingerprint": fingerprint,
                "verdict": prediction.verdict.value,
                "confidence": prediction.confidence,
                "model_version": prediction.model_version,
            },
        )
        return prediction
