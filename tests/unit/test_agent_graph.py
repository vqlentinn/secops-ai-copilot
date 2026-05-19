"""Unit tests for LangGraph pipeline."""

from __future__ import annotations

import pytest
from src.agent.graph import build_triage_graph
from src.agent.state import AgentState
from src.schemas.finding import Finding


@pytest.fixture
def minimal_state(sample_finding: Finding) -> AgentState:
    return AgentState(finding=sample_finding)


@pytest.mark.asyncio
async def test_triage_graph_completes(minimal_state: AgentState) -> None:
    graph = build_triage_graph()
    result = await graph.ainvoke(minimal_state)
    state = result if isinstance(result, AgentState) else AgentState.model_validate(result)
    assert state.category is not None
    assert state.triage_result is not None
    assert state.triage_result.finding_id == minimal_state.finding.id
