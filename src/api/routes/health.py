"""Health and readiness endpoints."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel, Field

from src import __version__
from src.core.config import get_settings

router = APIRouter()


class HealthResponse(BaseModel):
    status: str
    version: str


class ReadyResponse(BaseModel):
    status: str
    version: str
    vector_backend: str = "memory"
    qdrant: str | None = None
    llm_backend: str = "mock"
    ollama: str | None = None
    checks: dict[str, str] = Field(default_factory=dict)


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Liveness probe."""
    return HealthResponse(status="ok", version=__version__)


@router.get("/ready", response_model=ReadyResponse)
async def ready() -> ReadyResponse:
    """Readiness — optional Qdrant + Ollama when configured."""
    settings = get_settings()
    checks: dict[str, str] = {}
    overall = "ok"

    if settings.vector_store_backend == "qdrant":
        from src.retrieval.qdrant_utils import is_qdrant_healthy

        if is_qdrant_healthy(settings):
            checks["qdrant"] = "ok"
        else:
            checks["qdrant"] = "unavailable"
            overall = "degraded"

    if settings.uses_ollama and not settings.llm_mock_mode:
        from src.llm.ollama_health import is_ollama_healthy

        if is_ollama_healthy(settings):
            checks["ollama"] = "ok"
        else:
            checks["ollama"] = "unavailable"
            overall = "degraded"

    checks["llm"] = settings.llm_backend

    return ReadyResponse(
        status=overall,
        version=__version__,
        vector_backend=settings.vector_store_backend,
        qdrant=checks.get("qdrant"),
        llm_backend=settings.llm_backend,
        ollama=checks.get("ollama"),
        checks=checks,
    )
