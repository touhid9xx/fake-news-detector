"""Exception handlers: domain errors → uniform HTTP envelopes."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from domain.exceptions import (
    DomainError,
    PredictionError,
    TaskNotFoundError,
    ValidationError,
)

logger = logging.getLogger(__name__)


def _envelope(code: str, message: str, request_id: str) -> dict[str, Any]:
    return {
        "error": {
            "code": code,
            "message": message,
            "request_id": request_id,
        }
    }


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(ValidationError)
    async def validation_handler(request: Request, exc: ValidationError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "unknown")
        logger.warning(
            "validation_error",
            extra={"request_id": request_id, "error": str(exc)},
        )
        return JSONResponse(
            status_code=422,
            content=_envelope("VALIDATION_ERROR", str(exc), request_id),
        )

    @app.exception_handler(PredictionError)
    async def prediction_handler(request: Request, exc: PredictionError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "unknown")
        logger.error(
            "prediction_error",
            extra={"request_id": request_id, "error": str(exc)},
        )
        return JSONResponse(
            status_code=502,
            content=_envelope("PREDICTION_ERROR", str(exc), request_id),
        )

    @app.exception_handler(TaskNotFoundError)
    async def task_not_found_handler(request: Request, exc: TaskNotFoundError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "unknown")
        return JSONResponse(
            status_code=404,
            content=_envelope("TASK_NOT_FOUND", str(exc), request_id),
        )

    @app.exception_handler(DomainError)
    async def domain_fallback_handler(request: Request, exc: DomainError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "unknown")
        logger.error(
            "domain_error",
            extra={"request_id": request_id, "error": str(exc)},
        )
        return JSONResponse(
            status_code=400,
            content=_envelope("DOMAIN_ERROR", str(exc), request_id),
        )

    @app.exception_handler(Exception)
    async def unhandled_handler(request: Request, exc: Exception) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "unknown")
        logger.error(
            "unhandled_exception",
            extra={
                "request_id": request_id,
                "path": request.url.path,
                "error_type": type(exc).__name__,
            },
        )
        return JSONResponse(
            status_code=500,
            content=_envelope("INTERNAL_ERROR", "An unexpected error occurred.", request_id),
        )
