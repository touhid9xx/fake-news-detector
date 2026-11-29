from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from composition.container import build_container
from core.config import Settings
from core.logging import configure_logging


@asynccontextmanager
async def app_lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Build the container on startup, dispose on shutdown."""
    settings: Settings = app.state.settings
    configure_logging(settings.log_level, settings.log_format)

    container = await build_container(settings)
    app.state.container = container

    yield

    await container.dispose()
