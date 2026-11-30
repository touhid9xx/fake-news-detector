"""ClassifyArticleUseCase tests with fake ports."""

import pytest

from application.use_cases.classify_article import ClassifyArticleUseCase
from domain.exceptions import PredictionError
from domain.value_objects import Article, Prediction, Verdict


class FakePredictor:
    def __init__(self, result: Prediction | Exception) -> None:
        self._result = result
        self.call_count = 0
        self.last_article: Article | None = None

    async def predict(self, article: Article) -> Prediction:
        self.call_count += 1
        self.last_article = article
        if isinstance(self._result, Exception):
            raise self._result
        return self._result


class FakeCache:
    def __init__(self) -> None:
        self.store: dict[str, Prediction] = {}
        self.set_count = 0

    async def get(self, fingerprint: str) -> Prediction | None:
        return self.store.get(fingerprint)

    async def set(self, fingerprint: str, prediction: Prediction, ttl_seconds: int) -> None:
        self.set_count += 1
        self.store[fingerprint] = prediction


def _make_use_case(
    predictor: FakePredictor, cache: FakeCache | None = None
) -> ClassifyArticleUseCase:
    return ClassifyArticleUseCase(
        predictor=predictor,
        cache=cache or FakeCache(),
        cache_ttl_seconds=3600,
    )


@pytest.mark.asyncio
async def test_classify_returns_predictor_result_on_miss() -> None:
    expected = Prediction(verdict=Verdict.REAL, confidence=0.91, model_version="1.0.0")
    predictor = FakePredictor(expected)
    use_case = _make_use_case(predictor)

    result = await use_case.execute(Article(text="A valid article body for testing."))

    assert result == expected
    assert predictor.call_count == 1


@pytest.mark.asyncio
async def test_classify_passes_article_to_predictor() -> None:
    expected = Prediction(verdict=Verdict.FAKE, confidence=0.77, model_version="1.0.0")
    predictor = FakePredictor(expected)
    use_case = _make_use_case(predictor)

    article = Article(text="A valid article body for testing.")
    await use_case.execute(article)

    assert predictor.last_article is article


@pytest.mark.asyncio
async def test_classify_propagates_prediction_error() -> None:
    predictor = FakePredictor(PredictionError("model unavailable"))
    use_case = _make_use_case(predictor)

    with pytest.raises(PredictionError, match="model unavailable"):
        await use_case.execute(Article(text="A valid article body for testing."))


@pytest.mark.asyncio
async def test_classify_does_not_cache_on_predictor_failure() -> None:
    predictor = FakePredictor(PredictionError("boom"))
    cache = FakeCache()
    use_case = _make_use_case(predictor, cache)

    with pytest.raises(PredictionError):
        await use_case.execute(Article(text="A valid article body for testing."))

    assert cache.set_count == 0
