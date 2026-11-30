"""SPE #1: the ONLY place FastAPI() is constructed."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from composition.lifespan import app_lifespan
from core.config import Settings
from interfaces.api.v1.routes_check import router as check_router
from interfaces.api.v1.routes_health import router as health_router
from interfaces.errors import register_exception_handlers
from interfaces.middleware.request_id import RequestIDMiddleware


def create_app(settings: Settings) -> FastAPI:
    app = FastAPI(
        title="Fake News Detector",
        version=settings.model_version,
        lifespan=app_lifespan,
    )
    app.state.settings = settings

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

    # Root-level liveness/readiness — orchestrator probes (spec Rule 25).
    app.include_router(health_router)
    # Versioned business routes — spec Rule 15.
    app.include_router(check_router, prefix="/api/v1")

    return app
