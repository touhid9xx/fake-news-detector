"""Health and readiness endpoints."""

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

router = APIRouter(tags=["health"])


@router.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/readyz")
async def readyz(request: Request) -> JSONResponse:
    request_id = getattr(request.state, "request_id", "unknown")
    container = request.app.state.container

    redis_ok = False
    try:
        await container.redis_client.ping()
        redis_ok = True
    except Exception:
        pass

    model_ok = container.model_registry is not None and container.model_registry.is_loaded()

    status = "ok" if (redis_ok and model_ok) else "degraded"
    return JSONResponse(
        {
            "status": status,
            "redis": "ok" if redis_ok else "down",
            "model": "ok" if model_ok else "not_loaded",
            "request_id": request_id,
        }
    )
