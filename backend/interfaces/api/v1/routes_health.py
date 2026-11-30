"""Root-level liveness and readiness endpoints (spec Rule 25)."""

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

router = APIRouter(tags=["health"])


@router.get("/healthz")
async def healthz() -> dict[str, str]:
    """Liveness: process is up. Does not check dependencies."""
    return {"status": "ok"}


@router.get("/readyz")
async def readyz(request: Request) -> JSONResponse:
    """Readiness: Redis reachable AND model loaded. 200 when ok, 503 otherwise."""
    request_id = getattr(request.state, "request_id", "unknown")
    container = request.app.state.container

    redis_ok = False
    try:
        await container.redis_client.ping()
        redis_ok = True
    except Exception:
        pass

    model_ok = (
        container.model_registry is not None
        and container.model_registry.is_loaded()
    )

    ready = redis_ok and model_ok
    return JSONResponse(
        {
            "status": "ok" if ready else "degraded",
            "redis": "ok" if redis_ok else "down",
            "model": "ok" if model_ok else "not_loaded",
            "request_id": request_id,
        },
        status_code=200 if ready else 503,
    )
