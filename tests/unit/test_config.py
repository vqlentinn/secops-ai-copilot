"""Settings helpers."""

from src.core.config import Settings


def test_uses_ollama_when_primary_is_ollama() -> None:
    s = Settings(
        litellm_model_primary="ollama/mistral",
        litellm_model_classify="mistral/mistral-small",
        litellm_model_fallback="ollama/mistral",
    )
    assert s.uses_ollama is True


def test_llm_backend_mock() -> None:
    s = Settings(llm_mock_mode=True)
    assert s.llm_backend == "mock"


def test_llm_backend_ollama() -> None:
    s = Settings(
        llm_mock_mode=False,
        litellm_model_primary="ollama/mistral",
        litellm_model_classify="ollama/mistral",
    )
    assert s.llm_backend == "ollama"
