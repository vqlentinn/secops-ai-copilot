"""Langfuse client wrapper — optional, no-op when unconfigured."""

from __future__ import annotations

from typing import Any

from src.core.config import Settings, get_settings
from src.core.logging import get_logger

logger = get_logger(__name__)


class NoOpTrace:
    """Fallback trace when Langfuse is unavailable."""

    id: str | None = None

    def update(self, **kwargs: Any) -> None:
        pass

    def end(self, **kwargs: Any) -> None:
        pass


def get_langfuse_client(settings: Settings | None = None) -> Any | None:
    """Return Langfuse client or None if not configured."""
    settings = settings or get_settings()
    if not settings.langfuse_enabled:
        return None
    if not settings.langfuse_public_key or not settings.langfuse_secret_key:
        return None
    try:
        from langfuse import Langfuse

        return Langfuse(
            public_key=settings.langfuse_public_key,
            secret_key=settings.langfuse_secret_key.get_secret_value(),
            host=settings.langfuse_host,
        )
    except Exception as exc:
        logger.warning("langfuse_unavailable", error=str(exc))
        return None


def start_trace(name: str, *, metadata: dict[str, Any] | None = None) -> Any:
    """Start a Langfuse trace or return NoOpTrace."""
    client = get_langfuse_client()
    if client is None:
        trace = NoOpTrace()
        trace.id = None
        return trace
    try:
        return client.trace(name=name, metadata=metadata or {})
    except Exception as exc:
        logger.warning("langfuse_trace_failed", error=str(exc))
        trace = NoOpTrace()
        return trace
