"""Triage output models returned by the LangGraph agent."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from src.schemas.finding import Severity

TriageClassification = Literal["true_positive", "false_positive", "needs_review"]
Exploitability = Literal["none", "low", "medium", "high"]


class Citation(BaseModel):
    """Reference to a retrieved knowledge-base chunk."""

    source_id: str
    collection: Literal["cve_kb", "owasp_kb", "internal_policies"]
    excerpt: str
    point_id: str | None = None

    model_config = {"frozen": True}


class RemediationPlan(BaseModel):
    """Actionable remediation guidance."""

    summary: str
    steps: list[str] = Field(default_factory=list)
    code_patch_suggestion: str | None = None
    references: list[str] = Field(default_factory=list)


class JiraTicketDraft(BaseModel):
    """Jira-ready ticket payload."""

    title: str
    description: str
    acceptance_criteria: list[str] = Field(default_factory=list)
    labels: list[str] = Field(default_factory=list)


class TriageMetadata(BaseModel):
    """Tracing and cost metadata for observability."""

    graph_version: str = "0.1.0"
    model_primary: str | None = None
    model_classify: str | None = None
    tokens_in: int = 0
    tokens_out: int = 0
    cost_usd: float = 0.0
    latency_ms: int = 0
    langfuse_trace_id: str | None = None


class TriageResult(BaseModel):
    """Structured triage output after full agent pipeline."""

    finding_id: str
    classification: TriageClassification
    contextual_severity: Severity
    false_positive_likelihood: float = Field(ge=0.0, le=1.0)
    exploitability: Exploitability
    summary: str
    citations: list[Citation] = Field(default_factory=list)
    remediation: RemediationPlan
    ticket: JiraTicketDraft
    metadata: TriageMetadata = Field(default_factory=TriageMetadata)
