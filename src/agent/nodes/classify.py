"""Classify finding category node."""

from __future__ import annotations

from typing import Any

from src.agent.prompts.classify import CLASSIFY_SYSTEM, CLASSIFY_USER_TEMPLATE
from src.agent.state import AgentState
from src.core.deps import get_container
from src.llm.router import classify_model


async def classify_node(state: AgentState) -> dict[str, Any]:
    container = get_container()
    llm = container.get_llm()
    f = state.finding
    user = CLASSIFY_USER_TEMPLATE.format(
        tool=f.tool,
        rule_id=f.rule_id,
        severity=f.severity,
        message=f.message,
        file_path=f.file_path,
        cwe=", ".join(f.cwe),
    )
    data = await llm.complete_json(
        model=classify_model(container.settings),
        system=CLASSIFY_SYSTEM,
        user=user,
        finding=f,
        mock_key="classify",
    )
    return {"category": data.get("category", "other")}
