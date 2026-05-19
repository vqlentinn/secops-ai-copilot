"""Application configuration via Pydantic Settings (12-factor)."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # App
    app_env: Literal["development", "staging", "production"] = "development"
    app_name: str = "secops-ai-copilot"
    log_level: str = "INFO"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_key: SecretStr = Field(default=SecretStr("dev-key-change-me"))

    # Modes (dev-friendly defaults)
    llm_mock_mode: bool = True
    embedding_mock_mode: bool = True
    vector_store_backend: Literal["memory", "qdrant"] = "memory"
    auto_seed_knowledge: bool = True

    # LLM
    anthropic_api_key: SecretStr | None = None
    litellm_model_primary: str = "anthropic/claude-3-5-sonnet-20241022"
    litellm_model_classify: str = "mistral/mistral-small-latest"
    litellm_model_fallback: str = "ollama/mistral"
    ollama_base_url: str = "http://localhost:11434"
    llm_max_tokens: int = 4096
    llm_cost_cap_usd: float = 0.50

    # RAG
    embedding_model: str = "BAAI/bge-m3"
    reranker_model: str = "BAAI/bge-reranker-v2-m3"
    embedding_device: str = "cpu"
    embedding_batch_size: int = 16
    reranker_enabled: bool = True
    rag_top_k_retrieve: int = 20
    rag_top_k_rerank: int = 5
    hf_home: str = "./data/hf_cache"

    # Qdrant
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: SecretStr | None = None
    qdrant_wait_timeout_sec: int = 60
    qdrant_recreate_collections: bool = False
    qdrant_upsert_batch_size: int = 32
    qdrant_collection_cve: str = "cve_kb"
    qdrant_collection_owasp: str = "owasp_kb"
    qdrant_collection_policies: str = "internal_policies"

    # Database
    database_url: str = "sqlite+aiosqlite:///./data/secops_copilot.db"
    langgraph_checkpoint_path: str = "./data/langgraph_checkpoints.db"

    # Langfuse
    langfuse_public_key: str | None = None
    langfuse_secret_key: SecretStr | None = None
    langfuse_host: str = "http://localhost:3000"
    langfuse_enabled: bool = True

    # Guardrails
    presidio_enabled: bool = True
    presidio_use_nlp: bool = False  # requires spaCy model; regex fallback by default
    prompt_injection_enabled: bool = True
    rate_limit_per_minute: int = 30

    # Eval
    eval_golden_dataset: str = "tests/eval/golden_dataset.jsonl"
    eval_faithfulness_threshold: float = 0.90
    eval_regression_threshold_pct: float = 5.0

    @property
    def is_development(self) -> bool:
        return self.app_env == "development"

    @property
    def uses_ollama(self) -> bool:
        models = (self.litellm_model_primary, self.litellm_model_classify, self.litellm_model_fallback)
        return any(m.startswith("ollama/") for m in models)

    @property
    def llm_backend(self) -> str:
        """Human-readable LLM mode for health checks and logs."""
        if self.llm_mock_mode:
            return "mock"
        if self.uses_ollama:
            return "ollama"
        if self.anthropic_api_key and self.anthropic_api_key.get_secret_value():
            return "cloud"
        return "unknown"


@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton."""
    return Settings()
