"""Domain value object tests. Pure — no ports, no fakes."""

import pytest

from domain.exceptions import ValidationError
from domain.value_objects import Article, Prediction, Verdict


def test_article_accepts_valid_text() -> None:
    article = Article(text="This is a sufficiently long article body.")
    assert article.text == "This is a sufficiently long article body."


def test_article_strips_whitespace() -> None:
    article = Article(text="   This is a sufficiently long article body.   ")
    assert article.text == "This is a sufficiently long article body."


def test_article_rejects_too_short() -> None:
    with pytest.raises(ValidationError, match="at least 20 characters"):
        Article(text="too short")


def test_article_rejects_too_long() -> None:
    with pytest.raises(ValidationError, match="50,000 characters"):
        Article(text="a" * 50_001)


def test_article_fingerprint_is_stable() -> None:
    a = Article(text="Same text here, long enough to pass.")
    b = Article(text="Same text here, long enough to pass.")
    assert a.fingerprint == b.fingerprint
    assert len(a.fingerprint) == 64


def test_article_fingerprint_differs_for_different_text() -> None:
    a = Article(text="First article text, long enough to pass.")
    b = Article(text="Second article text, long enough to pass.")
    assert a.fingerprint != b.fingerprint


def test_prediction_accepts_valid_values() -> None:
    p = Prediction(verdict=Verdict.REAL, confidence=0.87, model_version="1.0.0")
    assert p.verdict is Verdict.REAL
    assert p.confidence == 0.87


def test_prediction_rejects_confidence_above_one() -> None:
    with pytest.raises(ValidationError, match="Confidence must be in"):
        Prediction(verdict=Verdict.FAKE, confidence=1.5, model_version="1.0.0")


def test_prediction_rejects_negative_confidence() -> None:
    with pytest.raises(ValidationError, match="Confidence must be in"):
        Prediction(verdict=Verdict.REAL, confidence=-0.1, model_version="1.0.0")


def test_prediction_rejects_empty_model_version() -> None:
    with pytest.raises(ValidationError, match="Model version must be non-empty"):
        Prediction(verdict=Verdict.REAL, confidence=0.5, model_version="")
