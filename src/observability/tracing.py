"""Langfuse tracing decorator."""

from __future__ import annotations

import functools
import time
from collections.abc import Callable
from typing import Any, TypeVar

from src.core.config import get_settings

F = TypeVar("F", bound=Callable[..., Any])


def trace(name: str) -> Callable[[F], F]:
    """Decorator to trace async functions with Langfuse when enabled."""

    def decorator(fn: F) -> F:
        @functools.wraps(fn)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            settings = get_settings()
            start = time.perf_counter()
            if not settings.langfuse_enabled:
                return await fn(*args, **kwargs)

            try:
                from langfuse.decorators import langfuse_context, observe

                @observe(name=name)
                async def _inner() -> Any:
                    return await fn(*args, **kwargs)

                result = await _inner()
                langfuse_context.update_current_trace(
                    metadata={"duration_ms": int((time.perf_counter() - start) * 1000)}
                )
                return result
            except Exception:
                return await fn(*args, **kwargs)

        return wrapper  # type: ignore[return-value]

    return decorator
