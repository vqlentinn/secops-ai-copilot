"""Self-critic faithfulness check."""

from __future__ import annotations

from typing import Any

from src.agent.state import AgentState
from src.core.deps import get_container
from src.llm.router import primary_model


async def self_critic_node(state: AgentState) -> dict[str, Any]:
    container = get_container()
    llm = container.get_llm()
    analysis = state.analysis
    if not analysis:
        return {"critic_score": 0.0, "critic_feedback": "No analysis to evaluate."}

    context_ids = {c.source_id for c in state.reranked_chunks}
    has_citations = bool(context_ids)
    user = f"Analysis: {analysis.summary}\nContext sources: {list(context_ids)}"
    data = await llm.complete_json(
        model=primary_model(container.settings),
        system="Score faithfulness 0-1. Output JSON: score, feedback",
        user=user,
        mock_key="critic",
    )
    score = float(data.get("score", 0.9 if has_citations else 0.5))
    if not has_citations:
        score = min(score, 0.7)
    return {
        "critic_score": score,
        "critic_feedback": data.get("feedback", ""),
        "critic_retries": state.critic_retries + 1,
    }
