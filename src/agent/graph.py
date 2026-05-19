"""LangGraph triage state machine."""

from __future__ import annotations

from typing import Any

from langgraph.graph import END, START, StateGraph

from src.agent.nodes.analyze import analyze_node
from src.agent.nodes.classify import classify_node
from src.agent.nodes.generate_remediation import generate_remediation_node
from src.agent.nodes.rerank import rerank_node
from src.agent.nodes.retrieve import retrieve_node
from src.agent.nodes.self_critic import self_critic_node
from src.agent.nodes.validate_output import validate_output_node
from src.agent.state import AgentState


def _should_retry_critic(state: AgentState) -> str:
    if state.critic_score is not None and state.critic_score < 0.85 and state.critic_retries < 2:
        return "analyze"
    return "generate_remediation"


def build_triage_graph() -> Any:
    """Build and compile the LangGraph triage workflow."""
    builder = StateGraph(AgentState)

    builder.add_node("classify", classify_node)
    builder.add_node("retrieve", retrieve_node)
    builder.add_node("rerank", rerank_node)
    builder.add_node("analyze", analyze_node)
    builder.add_node("self_critic", self_critic_node)
    builder.add_node("generate_remediation", generate_remediation_node)
    builder.add_node("validate_output", validate_output_node)

    builder.add_edge(START, "classify")
    builder.add_edge("classify", "retrieve")
    builder.add_edge("retrieve", "rerank")
    builder.add_edge("rerank", "analyze")
    builder.add_edge("analyze", "self_critic")
    builder.add_conditional_edges("self_critic", _should_retry_critic)
    builder.add_edge("generate_remediation", "validate_output")
    builder.add_edge("validate_output", END)

    return builder.compile()


async def run_triage(state: AgentState) -> AgentState:
    """Execute triage graph and return final state."""
    graph = build_triage_graph()
    from src.core.deps import get_container

    container = get_container()
    container.reset_cost_tracker()
    result = await graph.ainvoke(state)
    if isinstance(result, AgentState):
        return result
    return AgentState.model_validate(result)
