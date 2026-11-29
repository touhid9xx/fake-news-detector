"""Domain value objects. Pure, immutable, self-validating."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum

from domain.exceptions import ValidationError


class Verdict(StrEnum):
    """Binary classification outcome."""

    REAL = "real"
    FAKE = "fake"


@dataclass(frozen=True, slots=True)
class Article:
    """An article submitted for classification."""

    text: str
    submitted_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        stripped = self.text.strip()
        if len(stripped) < 20:
            raise ValidationError("Article text must be at least 20 characters.")
        if len(self.text) > 50_000:
            raise ValidationError("Article text exceeds 50,000 characters.")
        # Store normalized text (frozen dataclass requires object.__setattr__)
        object.__setattr__(self, "text", stripped)

    @property
    def fingerprint(self) -> str:
        """SHA-256 of normalized text — used for caching in B4."""
        import hashlib

        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class Prediction:
    """The result of classifying an article."""

    verdict: Verdict
    confidence: float
    model_version: str

    def __post_init__(self) -> None:
        if not (0.0 <= self.confidence <= 1.0):
            raise ValidationError(f"Confidence must be in [0,1], got {self.confidence}")
        if not self.model_version:
            raise ValidationError("Model version must be non-empty.")
