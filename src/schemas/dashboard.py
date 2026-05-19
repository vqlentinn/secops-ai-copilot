"""Dashboard list/summary models."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from src.schemas.finding import FindingTool, Severity
from src.schemas.triage import Exploitability, TriageClassification


class TriageListItem(BaseModel):
    """Summary row for the triage dashboard table."""

    finding_id: str
    tool: FindingTool | None = None
    rule_id: str | None = None
    file_path: str | None = None
    message: str | None = None
    classification: TriageClassification
    contextual_severity: Severity
    exploitability: Exploitability
    false_positive_likelihood: float = Field(ge=0.0, le=1.0)
    summary: str
    cost_usd: float = 0.0
    created_at: datetime
