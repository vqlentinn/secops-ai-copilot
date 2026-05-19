"""Ollama connectivity check for readiness probes."""

from __future__ import annotations

import httpx

from src.core.config import Settings


def is_ollama_healthy(settings: Settings, *, timeout_sec: float = 2.0) -> bool:
    """Return True if Ollama responds on /api/tags."""
    if settings.llm_mock_mode:
        return True
    models = (
        settings.litellm_model_primary,
        settings.litellm_model_classify,
        settings.litellm_model_fallback,
    )
    if not any(m.startswith("ollama/") for m in models):
        return True
    url = f"{settings.ollama_base_url.rstrip('/')}/api/tags"
    try:
        resp = httpx.get(url, timeout=timeout_sec)
        return resp.status_code == 200
    except Exception:
        return False
