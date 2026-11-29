"""Use case: classify a single article via the predictor port."""

from __future__ import annotations

import logging

from application.ports import PredictorPort
from domain.value_objects import Article, Prediction

logger = logging.getLogger(__name__)


class ClassifyArticleUseCase:
    """Orchestrates prediction. No I/O, no framework imports."""

    def __init__(self, predictor: PredictorPort) -> None:
        self._predictor = predictor

    async def execute(self, article: Article) -> Prediction:
        logger.info(
            "classify_article_started",
            extra={"fingerprint": article.fingerprint, "length": len(article.text)},
        )
        prediction = await self._predictor.predict(article)
        logger.info(
            "classify_article_completed",
            extra={
                "fingerprint": article.fingerprint,
                "verdict": prediction.verdict.value,
                "confidence": prediction.confidence,
                "model_version": prediction.model_version,
            },
        )
        return prediction
