from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from composition.lifespan import app_lifespan
from core.config import Settings
from infrastructure.external.model_registry import ModelRegistry
from interfaces.api.v1.routes_health import router as health_router
from interfaces.errors import register_exception_handlers
from interfaces.middleware.request_id import RequestIDMiddleware


def create_app(settings: Settings, model_registry: ModelRegistry | None = None) -> FastAPI:
    """App factory. Tests call this with test Settings."""
    app = FastAPI(
        title="Fake News Detector",
        version=settings.model_version,
        lifespan=app_lifespan,
    )
    app.state.settings = settings
    app.state.model_registry = model_registry
    origins = settings.cors_origins_list
    if origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    app.add_middleware(RequestIDMiddleware)
    register_exception_handlers(app)

    app.include_router(health_router, prefix="/api/v1")

    return app
