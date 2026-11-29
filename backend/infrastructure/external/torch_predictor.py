"""TorchPredictorAdapter: implements PredictorPort via ModelRegistry."""

from __future__ import annotations

import asyncio
import logging

import torch

from application.ports import ModelRegistryPort
from application.preprocess import encode
from domain.exceptions import PredictionError
from domain.value_objects import Article, Prediction, Verdict

logger = logging.getLogger(__name__)


class TorchPredictorAdapter:
    """Adapter that runs the LSTM forward pass on CPU."""

    def __init__(self, registry: ModelRegistryPort) -> None:
        self._registry = registry

    async def predict(self, article: Article) -> Prediction:
        if not self._registry.is_loaded():
            raise PredictionError("Model is not loaded.")
        # Offload CPU-bound torch work to a thread to avoid blocking the loop.
        return await asyncio.to_thread(self._predict_sync, article)

    def _predict_sync(self, article: Article) -> Prediction:
        try:
            model, vocab, metadata = self._registry.get()
            max_len = int(metadata.get("max_len", 500))
            model_version = str(metadata.get("version", "unknown"))

            ids = encode(article.text, vocab, max_len=max_len)
            input_tensor = torch.tensor([ids], dtype=torch.long)

            with torch.no_grad():
                logit = model(input_tensor).item()
            prob_real = torch.sigmoid(torch.tensor(logit)).item()

            verdict = Verdict.REAL if prob_real >= 0.5 else Verdict.FAKE
            confidence = prob_real if verdict is Verdict.REAL else 1.0 - prob_real

            return Prediction(
                verdict=verdict,
                confidence=float(confidence),
                model_version=model_version,
            )
        except Exception as e:
            logger.error(
                "predictor_failed",
                extra={"error_type": type(e).__name__, "error": str(e)},
            )
            raise PredictionError(f"Prediction failed: {e}") from e
