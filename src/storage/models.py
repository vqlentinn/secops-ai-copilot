"""SQLModel persistence models."""

from __future__ import annotations

from datetime import datetime

from sqlmodel import Field, SQLModel


class FindingRecord(SQLModel, table=True):
    __tablename__ = "findings"

    id: str = Field(primary_key=True)
    tool: str
    severity: str
    rule_id: str
    file_path: str
    message: str
    payload_json: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class TriageRecord(SQLModel, table=True):
    __tablename__ = "triage_results"

    id: int | None = Field(default=None, primary_key=True)
    finding_id: str = Field(foreign_key="findings.id", index=True)
    result_json: str
    classification: str
    contextual_severity: str
    cost_usd: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)
