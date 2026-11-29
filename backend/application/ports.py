"""Application ports. No infrastructure imports."""

from __future__ import annotations

from typing import Any, Protocol


class ModelRegistryPort(Protocol):
    """Provides access to the loaded model, vocabulary, and metadata."""

    def get(self) -> tuple[Any, dict[str, int], dict[str, Any]]:
        """Return (model, vocab, metadata). Model is opaque to application."""
        ...

    def is_loaded(self) -> bool:
        """True if artifacts were loaded successfully."""
        ...
