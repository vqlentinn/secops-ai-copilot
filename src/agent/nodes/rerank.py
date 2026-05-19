"""Rerank retrieved chunks."""

from __future__ import annotations

import asyncio
from typing import Any

from src.agent.state import AgentState
from src.core.deps import get_container


async def rerank_node(state: AgentState) -> dict[str, Any]:
    container = get_container()
    f = state.finding
    query = f"{state.category or ''} {f.message} {f.rule_id}"
    reranked = await asyncio.to_thread(
        container.reranker.rerank,
        query,
        state.retrieved_chunks,
        container.settings.rag_top_k_rerank,
    )
    return {"reranked_chunks": reranked}
