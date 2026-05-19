"""Parallel retrieval from CVE, OWASP, and policy collections."""

from __future__ import annotations

import asyncio
from typing import Any

from src.agent.state import AgentState
from src.core.deps import get_container
from src.schemas.retrieval import RetrievedChunk


async def retrieve_node(state: AgentState) -> dict[str, Any]:
    container = get_container()
    store = container.vector_store
    settings = container.settings
    f = state.finding
    query = f"{f.message} {f.rule_id} {' '.join(f.cwe)} {' '.join(f.cve)}"

    collections = [
        (settings.qdrant_collection_cve, "cve_kb"),
        (settings.qdrant_collection_owasp, "owasp_kb"),
        (settings.qdrant_collection_policies, "internal_policies"),
    ]

    async def _search(coll: str, label: str) -> list[RetrievedChunk]:
        results = await asyncio.to_thread(
            store.search,
            coll,
            query,
            limit=settings.rag_top_k_retrieve,
            tenant_id=state.tenant_id if label == "internal_policies" else None,
        )
        return [
            RetrievedChunk(
                source_id=r.id,
                collection=label,  # type: ignore[arg-type]
                text=r.text,
                score=r.score,
                point_id=r.id,
                metadata=r.metadata,
            )
            for r in results
        ]

    batches = await asyncio.gather(*[_search(coll, label) for coll, label in collections])
    chunks = [ch for batch in batches for ch in batch]
    return {"retrieved_chunks": chunks}
