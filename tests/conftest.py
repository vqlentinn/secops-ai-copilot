"""Pytest fixtures."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from src.core.config import get_settings
from src.core.deps import reset_container
from src.schemas.finding import Finding


@pytest.fixture(autouse=True)
def _reset_app_container(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    db_path = tmp_path / "test.db"
    # Isolate tests from developer .env (API key, backends, etc.)
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("API_KEY", "dev-key-change-me")
    monkeypatch.setenv("LLM_MOCK_MODE", "true")
    monkeypatch.setenv("EMBEDDING_MOCK_MODE", "true")
    monkeypatch.setenv("VECTOR_STORE_BACKEND", "memory")
    monkeypatch.setenv("LANGFUSE_ENABLED", "false")
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{db_path}")
    get_settings.cache_clear()  # type: ignore[attr-defined]
    reset_container()
    yield
    reset_container()
    get_settings.cache_clear()  # type: ignore[attr-defined]


@pytest.fixture
def api_key_headers() -> dict[str, str]:
    """Headers matching the API key pinned in tests."""
    return {"X-API-Key": get_settings().api_key.get_secret_value()}


@pytest.fixture
def sample_semgrep_payload() -> dict[str, Any]:
    path = Path(__file__).parent.parent / "data" / "sample_findings" / "semgrep_sample.json"
    return json.loads(path.read_text())


@pytest.fixture
def sample_finding() -> Finding:
    return Finding(
        id="test-finding-1",
        tool="semgrep",
        severity="high",
        rule_id="python.lang.security.audit.sqli.formatted-sql-query",
        file_path="app/db/queries.py",
        line=42,
        code_snippet='cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")',
        message="Possible SQL injection via string formatting",
        cwe=["CWE-89: SQL Injection"],
        raw={},
    )
