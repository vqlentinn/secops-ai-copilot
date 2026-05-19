"""Seed knowledge bases from fixtures."""

from __future__ import annotations

import json
from pathlib import Path

from src.core.config import Settings
from src.core.logging import get_logger
from src.retrieval.chunker import chunk_text
from src.retrieval.qdrant_utils import wait_for_qdrant
from src.retrieval.vector_store import Document, VectorStore

logger = get_logger(__name__)
FIXTURES = Path(__file__).parent.parent.parent / "data"
POLICIES_DIR = FIXTURES / "policies"


def seed_knowledge_base(store: VectorStore, settings: Settings) -> dict[str, int]:
    """Load CVE, OWASP, and policy documents into vector collections."""
    if settings.vector_store_backend == "qdrant":
        wait_for_qdrant(settings)
        logger.info(
            "qdrant_seed_start",
            recreate=settings.qdrant_recreate_collections,
            url=settings.qdrant_url,
        )

    counts: dict[str, int] = {}

    cve_path = FIXTURES / "fixtures" / "cve_sample.json"
    cve_items = json.loads(cve_path.read_text())
    cve_docs: list[Document] = []
    for item in cve_items:
        text = f"{item['id']}: {item['summary']} CVSS {item.get('cvss', 'N/A')} {item.get('cwe', '')}"
        for ch in chunk_text(text, parent_id=item["id"]):
            cve_docs.append(
                Document(
                    id=ch.chunk_id,
                    collection=settings.qdrant_collection_cve,
                    text=ch.text,
                    metadata={"cve_id": item["id"], "cwe": item.get("cwe")},
                )
            )
    store.upsert(settings.qdrant_collection_cve, cve_docs)
    counts[settings.qdrant_collection_cve] = len(cve_docs)

    owasp_path = FIXTURES / "fixtures" / "owasp_sample.json"
    owasp_items = json.loads(owasp_path.read_text())
    owasp_docs: list[Document] = []
    for item in owasp_items:
        text = f"{item['title']}: {item['text']}"
        for ch in chunk_text(text, parent_id=item["id"]):
            owasp_docs.append(
                Document(
                    id=ch.chunk_id,
                    collection=settings.qdrant_collection_owasp,
                    text=ch.text,
                    metadata={"owasp_id": item["id"]},
                )
            )
    store.upsert(settings.qdrant_collection_owasp, owasp_docs)
    counts[settings.qdrant_collection_owasp] = len(owasp_docs)

    policy_docs: list[Document] = []
    for path in POLICIES_DIR.glob("*.md"):
        content = path.read_text()
        parent_id = path.stem
        for ch in chunk_text(content, parent_id=parent_id):
            policy_docs.append(
                Document(
                    id=ch.chunk_id,
                    collection=settings.qdrant_collection_policies,
                    text=ch.text,
                    metadata={"policy": parent_id, "tenant_id": "default"},
                )
            )
    store.upsert(settings.qdrant_collection_policies, policy_docs)
    counts[settings.qdrant_collection_policies] = len(policy_docs)

    logger.info("knowledge_base_seeded", counts=counts)
    return counts
