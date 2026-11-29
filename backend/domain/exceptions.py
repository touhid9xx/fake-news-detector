"""Domain exceptions. No I/O imports."""

from __future__ import annotations


class DomainError(Exception):
    """Base class for all domain-layer errors."""


class ValidationError(DomainError):
    """Raised when an input violates a domain invariant."""


class PredictionError(DomainError):
    """Raised when a predictor cannot produce a prediction."""


class TaskNotFoundError(DomainError):
    """Raised when an async task ID does not exist."""
