"""Request-level guardrails middleware."""

from __future__ import annotations

from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from src.core.config import get_settings
from src.core.exceptions import GuardrailViolationError
from src.guardrails.injection import is_prompt_injection


class GuardrailsMiddleware(BaseHTTPMiddleware):
    """Scan raw body for injection patterns on write endpoints."""

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        settings = get_settings()
        if (
            settings.prompt_injection_enabled
            and request.method in ("POST", "PUT", "PATCH")
            and request.url.path.startswith("/api/")
        ):
            body = await request.body()
            if body and is_prompt_injection(body.decode("utf-8", errors="ignore")):
                raise GuardrailViolationError(
                    "Request blocked: prompt injection detected",
                    violation_type="injection",
                )

        return await call_next(request)
