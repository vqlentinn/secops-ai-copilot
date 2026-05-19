"""Ollama health probe."""

from unittest.mock import MagicMock, patch

from src.core.config import Settings
from src.llm.ollama_health import is_ollama_healthy


def test_skips_when_mock_mode() -> None:
    s = Settings(llm_mock_mode=True, litellm_model_primary="ollama/mistral")
    assert is_ollama_healthy(s) is True


def test_skips_when_not_ollama() -> None:
    s = Settings(llm_mock_mode=False, litellm_model_primary="anthropic/claude-3-5-sonnet")
    assert is_ollama_healthy(s) is True


@patch("src.llm.ollama_health.httpx.get")
def test_healthy_on_200(mock_get: MagicMock) -> None:
    mock_get.return_value.status_code = 200
    s = Settings(
        llm_mock_mode=False,
        litellm_model_primary="ollama/mistral",
        ollama_base_url="http://localhost:11434",
    )
    assert is_ollama_healthy(s) is True


@patch("src.llm.ollama_health.httpx.get", side_effect=OSError("connection refused"))
def test_unhealthy_on_error(mock_get: MagicMock) -> None:
    s = Settings(
        llm_mock_mode=False,
        litellm_model_primary="ollama/mistral",
    )
    assert is_ollama_healthy(s) is False
