"""TorchPredictorAdapter against tiny fixture artifacts."""

from pathlib import Path

import pytest

from domain.exceptions import PredictionError
from domain.value_objects import Article, Verdict
from infrastructure.external.model_registry import ModelRegistry
from infrastructure.external.torch_predictor import TorchPredictorAdapter

FIXTURE_DIR = Path(__file__).parent.parent / "fixtures" / "tiny_artifacts"


@pytest.fixture
def loaded_registry() -> ModelRegistry:
    registry = ModelRegistry(FIXTURE_DIR, expected_version="1.0.0")
    registry.load()
    return registry


@pytest.mark.asyncio
async def test_predictor_returns_valid_prediction(loaded_registry: ModelRegistry) -> None:
    predictor = TorchPredictorAdapter(loaded_registry)
    article = Article(text="A valid article body for testing the predictor.")

    prediction = await predictor.predict(article)

    assert prediction.verdict in {Verdict.REAL, Verdict.FAKE}
    assert 0.0 <= prediction.confidence <= 1.0
    assert prediction.model_version == "1.0.0"


@pytest.mark.asyncio
async def test_predictor_raises_when_model_not_loaded() -> None:
    registry = ModelRegistry(FIXTURE_DIR, expected_version="1.0.0")  # never load()
    predictor = TorchPredictorAdapter(registry)
    article = Article(text="A valid article body for testing the predictor.")

    with pytest.raises(PredictionError, match="not loaded"):
        await predictor.predict(article)


@pytest.mark.asyncio
async def test_predictor_deterministic_on_same_input(loaded_registry: ModelRegistry) -> None:
    predictor = TorchPredictorAdapter(loaded_registry)
    article = Article(text="A valid article body for testing the predictor.")

    first = await predictor.predict(article)
    second = await predictor.predict(article)

    assert first.verdict == second.verdict
    assert first.confidence == pytest.approx(second.confidence, abs=1e-6)
