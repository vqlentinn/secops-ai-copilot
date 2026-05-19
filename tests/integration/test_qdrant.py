"""Qdrant integration tests — run with RUN_QDRANT_TESTS=1."""

from __future__ import annotations

import os

import pytest
from src.core.config import Settings
from src.retrieval.embedder import MockEmbedder
from src.retrieval.qdrant_utils import is_qdrant_healthy, wait_for_qdrant
from src.retrieval.vector_store import Document, QdrantVectorStore

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_QDRANT_TESTS") != "1",
    reason="Set RUN_QDRANT_TESTS=1 and start Qdrant (docker compose up -d qdrant)",
)


@pytest.fixture
def qdrant_settings(monkeypatch: pytest.MonkeyPatch) -> Settings:
    monkeypatch.setenv("VECTOR_STORE_BACKEND", "qdrant")
    monkeypatch.setenv("QDRANT_URL", "http://localhost:6333")
    monkeypatch.setenv("QDRANT_RECREATE_COLLECTIONS", "true")
    from src.core.config import get_settings

    get_settings.cache_clear()  # type: ignore[attr-defined]
    return get_settings()


def test_qdrant_health(qdrant_settings: Settings) -> None:
    wait_for_qdrant(qdrant_settings, timeout_sec=10)
    assert is_qdrant_healthy(qdrant_settings)


def test_qdrant_upsert_and_search(qdrant_settings: Settings) -> None:
    wait_for_qdrant(qdrant_settings, timeout_sec=10)
    embedder = MockEmbedder(dim=128)
    store = QdrantVectorStore(qdrant_settings, embedder)
    coll = "test_collection"
    docs = [
        Document(id="doc-1", collection=coll, text="SQL injection CWE-89", metadata={"cwe": "CWE-89"}),
        Document(id="doc-2", collection=coll, text="Cross-site scripting XSS", metadata={}),
    ]
    store.upsert(coll, docs)
    hits = store.search(coll, "SQL injection", limit=2)
    assert len(hits) >= 1
    assert hits[0].score > 0
