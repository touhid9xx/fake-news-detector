"""Dev-only launcher. Loads Settings and hands them to the app factory.

Not a composition root: delegates to load_settings() and create_app(), both
in composition/. Production uses `uvicorn composition.asgi:get_app --factory`;
this file exists only for `python run_dev.py` convenience and enables reload.
"""

from __future__ import annotations

import uvicorn

_UVICORN_LEVELS = {"debug", "info", "warning", "error", "critical", "trace"}


def main() -> None:
    from core.config import load_settings

    settings = load_settings()
    if not getattr(settings, "debug", False):
        raise SystemExit(
            "dev_launcher is dev-only; use the ASGI factory in production"
        )

    level = settings.log_level.lower()
    if level not in _UVICORN_LEVELS:
        level = "info"

    uvicorn.run(
        "composition.asgi:get_app",   # zero-arg factory; loads Settings internally
        factory=True,
        host=settings.api_host,
        port=settings.api_port,
        log_level=level,
        log_config=None,              # structlog owns logging
        reload=True,
        reload_dirs=["backend", "composition", "core"],
    )


if __name__ == "__main__":
    main()
