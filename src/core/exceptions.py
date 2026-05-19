"""Application-specific exceptions."""

from __future__ import annotations


class SecOpsCopilotError(Exception):
    """Base exception for the application."""


class ConfigurationError(SecOpsCopilotError):
    """Invalid or missing configuration."""


class GuardrailViolationError(SecOpsCopilotError):
    """Input or output blocked by guardrails."""

    def __init__(self, message: str, *, violation_type: str) -> None:
        super().__init__(message)
        self.violation_type = violation_type


class ParserError(SecOpsCopilotError):
    """Failed to parse scanner output."""


class RetrievalError(SecOpsCopilotError):
    """Vector store or RAG pipeline failure."""


class AgentError(SecOpsCopilotError):
    """LangGraph agent execution failure."""


class LLMError(SecOpsCopilotError):
    """LLM provider error or cost cap exceeded."""
