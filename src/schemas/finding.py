"""Security scanner finding models."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

FindingTool = Literal["semgrep", "trivy", "gitleaks"]
Severity = Literal["low", "medium", "high", "critical"]


class Finding(BaseModel):
    """Normalized security finding from SAST, SCA, or secret scanning tools."""

    id: str = Field(..., description="Stable unique identifier for this finding")
    tool: FindingTool
    severity: Severity
    rule_id: str
    file_path: str
    line: int | None = None
    code_snippet: str | None = None
    message: str
    cwe: list[str] = Field(default_factory=list)
    cve: list[str] = Field(default_factory=list)
    raw: dict[str, Any] = Field(
        default_factory=dict,
        description="Original scanner payload for audit and debugging",
    )

    model_config = {"frozen": True}
