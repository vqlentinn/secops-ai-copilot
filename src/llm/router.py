"""Model routing helpers."""

from __future__ import annotations

from src.core.config import Settings


def classify_model(settings: Settings) -> str:
    return "mock" if settings.llm_mock_mode else settings.litellm_model_classify


def primary_model(settings: Settings) -> str:
    return "mock" if settings.llm_mock_mode else settings.litellm_model_primary
