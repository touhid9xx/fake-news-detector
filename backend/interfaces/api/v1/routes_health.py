"""Health and readiness endpoints."""

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

router = APIRouter(tags=["health"])


@router.get("/healthz")
async def healthz() -> dict[str, str]:
    """Liveness probe. Always returns 200 if process is alive."""
    return {"status": "ok"}


@router.get("/readyz")
async def readyz(request: Request) -> JSONResponse:
    """Readiness: Redis reachable + model loaded (model check added B2)."""
    request_id = getattr(request.state, "request_id", "unknown")
    container = request.app.state.container

    try:
        await container.redis_client.ping()
        redis_ok = True
    except Exception:
        redis_ok = False

    status = "ok" if redis_ok else "degraded"
    status_code = 200 if redis_ok else 503

    return JSONResponse(
        status_code=status_code,
        content={
            "status": status,
            "redis": "ok" if redis_ok else "unreachable",
            "model": "not_loaded",  # wired in B2
            "request_id": request_id,
        },
    )
