"""LangGraph agent state — Pydantic model with explicit versioning."""

from __future__ import annotations

from pydantic import BaseModel, Field

from src.schemas.finding import Finding
from src.schemas.retrieval import RetrievedChunk
from src.schemas.triage import TriageResult

STATE_VERSION = "0.1.0"


class AnalysisDraft(BaseModel):
    """Intermediate analysis from the impact node."""

    summary: str
    contextual_severity: str
    false_positive_likelihood: float
    exploitability: str
    reasoning: str = ""


class AgentState(BaseModel):
    """Mutable state passed between LangGraph nodes."""

    version: str = STATE_VERSION
    finding: Finding
    tenant_id: str = "default"

    # Node outputs (populated progressively)
    category: str | None = None
    retrieved_chunks: list[RetrievedChunk] = Field(default_factory=list)
    reranked_chunks: list[RetrievedChunk] = Field(default_factory=list)
    analysis: AnalysisDraft | None = None
    critic_score: float | None = None
    critic_feedback: str | None = None
    triage_result: TriageResult | None = None

    # Control flow
    classify_retries: int = 0
    critic_retries: int = 0
    validation_retries: int = 0
    errors: list[str] = Field(default_factory=list)

    # Observability
    trace_id: str | None = None

    model_config = {"arbitrary_types_allowed": True}
