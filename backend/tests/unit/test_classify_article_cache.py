"""Cache hit/miss behavior of ClassifyArticleUseCase."""

import pytest

from application.use_cases.classify_article import ClassifyArticleUseCase
from domain.value_objects import Article, Prediction, Verdict


class FakePredictor:
    def __init__(self, result: Prediction) -> None:
        self._result = result
        self.call_count = 0

    async def predict(self, article: Article) -> Prediction:
        self.call_count += 1
        return self._result


class FakeCache:
    def __init__(self, preload: Prediction | None = None) -> None:
        self.store: dict[str, Prediction] = {}
        self.set_count = 0
        if preload is not None:
            # fingerprint computed lazily in test — see tests below
            pass

    async def get(self, fingerprint: str) -> Prediction | None:
        return self.store.get(fingerprint)

    async def set(self, fingerprint: str, prediction: Prediction, ttl_seconds: int) -> None:
        self.set_count += 1
        self.store[fingerprint] = prediction


@pytest.mark.asyncio
async def test_cache_miss_calls_predictor_and_caches() -> None:
    expected = Prediction(verdict=Verdict.REAL, confidence=0.88, model_version="1.0.0")
    predictor = FakePredictor(expected)
    cache = FakeCache()
    use_case = ClassifyArticleUseCase(predictor, cache, 3600)

    article = Article(text="A valid article body for testing cache behavior.")
    result = await use_case.execute(article)

    assert result == expected
    assert predictor.call_count == 1
    assert cache.set_count == 1
    assert cache.store[article.fingerprint] == expected


@pytest.mark.asyncio
async def test_cache_hit_skips_predictor() -> None:
    expected = Prediction(verdict=Verdict.FAKE, confidence=0.92, model_version="1.0.0")
    predictor = FakePredictor(expected)
    cache = FakeCache()
    article = Article(text="A valid article body for testing cache behavior.")
    await cache.set(article.fingerprint, expected, 3600)

    use_case = ClassifyArticleUseCase(predictor, cache, 3600)
    result = await use_case.execute(article)

    assert result == expected
    assert predictor.call_count == 0
    assert cache.set_count == 1  # only the preload, not a re-write
