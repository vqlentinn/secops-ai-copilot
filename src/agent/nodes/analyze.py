"""Analyze impact node."""

from __future__ import annotations

from typing import Any

from src.agent.prompts.analyze import ANALYZE_SYSTEM, ANALYZE_USER_TEMPLATE
from src.agent.state import AgentState, AnalysisDraft
from src.core.deps import get_container
from src.llm.normalize import clamp_float, get_str
from src.llm.router import primary_model


def _format_context(state: AgentState) -> str:
    return "\n---\n".join(
        f"[{c.collection}] {c.source_id}: {c.text[:500]}" for c in state.reranked_chunks
    )


async def analyze_node(state: AgentState) -> dict[str, Any]:
    container = get_container()
    llm = container.get_llm()
    f = state.finding
    finding_block = f.model_dump_json()
    user = ANALYZE_USER_TEMPLATE.format(finding=finding_block, context=_format_context(state))
    data = await llm.complete_json(
        model=primary_model(container.settings),
        system=ANALYZE_SYSTEM,
        user=user,
        finding=f,
        mock_key="analyze",
    )
    analysis = AnalysisDraft(
        summary=get_str(data, "summary"),
        contextual_severity=data.get("contextual_severity", f.severity),
        false_positive_likelihood=clamp_float(
            data.get("false_positive_likelihood"), default=0.3
        ),
        exploitability=data.get("exploitability", "medium"),
        reasoning=get_str(data, "reasoning"),
    )
    return {"analysis": analysis}
