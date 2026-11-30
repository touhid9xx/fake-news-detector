"""ASGI entrypoint for uvicorn.

Zero-argument callable. Loads Settings and delegates to create_app().
This module is part of composition/ (the only layer allowed to wire).
"""

from __future__ import annotations

from core.config import load_settings
from composition.app_factory import create_app


def get_app():
    """Zero-arg factory for `uvicorn composition.asgi:get_app --factory`."""
    return create_app(load_settings())
