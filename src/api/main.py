"""FastAPI application entrypoint."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import Response
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from src.api.middleware.rate_limit import limiter
from src.api.routes import dashboard, findings, health, triage
from src.core.config import get_settings
from src.core.deps import get_container
from src.core.exceptions import GuardrailViolationError, ParserError, SecOpsCopilotError
from src.core.logging import get_logger, setup_logging
from src.observability.metrics import metrics_payload

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Startup and shutdown hooks."""
    setup_logging()
    settings = get_settings()
    container = get_container()
    await container.repository.init_db()
    container.ensure_seeded()
    logger.info("app_starting", app_name=settings.app_name, env=settings.app_env)
    yield
    logger.info("app_stopping")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        description="AI Copilot for security findings triage (SAST/SCA)",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    @app.exception_handler(GuardrailViolationError)
    async def guardrail_handler(_: Request, exc: GuardrailViolationError) -> Response:
        from fastapi.responses import JSONResponse

        return JSONResponse(status_code=400, content={"detail": str(exc), "type": exc.violation_type})

    @app.exception_handler(ParserError)
    async def parser_handler(_: Request, exc: ParserError) -> Response:
        from fastapi.responses import JSONResponse

        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(SecOpsCopilotError)
    async def app_error_handler(_: Request, exc: SecOpsCopilotError) -> Response:
        from fastapi.responses import JSONResponse

        return JSONResponse(status_code=500, content={"detail": str(exc)})

    app.include_router(health.router, tags=["health"])
    app.include_router(dashboard.router)
    app.include_router(findings.router, tags=["findings"])
    app.include_router(triage.router, tags=["triage"])

    @app.get("/metrics")
    async def metrics() -> Response:
        return Response(content=metrics_payload(), media_type="text/plain; version=0.0.4")

    return app


app = create_app()


def run() -> None:
    """CLI entrypoint for uvicorn."""
    settings = get_settings()
    uvicorn.run(
        "src.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.is_development,
    )


if __name__ == "__main__":
    run()
