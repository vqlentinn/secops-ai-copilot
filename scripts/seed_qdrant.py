#!/usr/bin/env python3
"""Seed Qdrant with bge-m3 embeddings from fixtures.

Usage:
  docker compose up -d qdrant
  cp .env.real.example .env   # or export vars below
  python scripts/seed_qdrant.py [--recreate]
"""

from __future__ import annotations

import argparse
import os
import sys

# Force real RAG mode for this script
os.environ.setdefault("EMBEDDING_MOCK_MODE", "false")
os.environ.setdefault("VECTOR_STORE_BACKEND", "qdrant")
os.environ.setdefault("LLM_MOCK_MODE", "true")


def main() -> int:
    parser = argparse.ArgumentParser(description="Seed Qdrant knowledge base")
    parser.add_argument(
        "--recreate",
        action="store_true",
        help="Drop and recreate collections before seeding",
    )
    args = parser.parse_args()

    if args.recreate:
        os.environ["QDRANT_RECREATE_COLLECTIONS"] = "true"

    from src.core.config import get_settings
    from src.core.deps import reset_container
    from src.core.logging import setup_logging
    from src.ingestion.seed import seed_knowledge_base
    from src.retrieval.embedder import build_embedder
    from src.retrieval.vector_store import build_vector_store

    setup_logging()
    get_settings.cache_clear()  # type: ignore[attr-defined]
    reset_container()

    settings = get_settings()
    print(
        f"Seeding Qdrant at {settings.qdrant_url} "
        f"(model={settings.embedding_model}, device={settings.embedding_device})"
    )

    embedder = build_embedder(settings, lazy=False)
    store = build_vector_store(settings, embedder)
    counts = seed_knowledge_base(store, settings)

    print("Done:", counts)

    # Smoke search
    from src.retrieval.vector_store import QdrantVectorStore

    if isinstance(store, QdrantVectorStore):
        hits = store.search(
            settings.qdrant_collection_cve,
            "SQL injection vulnerability",
            limit=3,
        )
        print(f"\nSmoke search ({len(hits)} hits):")
        for h in hits:
            print(f"  [{h.score:.3f}] {h.text[:80]}...")

    return 0


if __name__ == "__main__":
    sys.exit(main())
