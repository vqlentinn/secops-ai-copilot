"""Integration test — full triage pipeline."""

from __future__ import annotations

import pytest
from src.agent.service import triage_finding
from src.schemas.finding import Finding


@pytest.mark.integration
@pytest.mark.asyncio
async def test_full_triage_pipeline(sample_finding: Finding) -> None:
    result = await triage_finding(sample_finding, persist=False)
    assert result.finding_id == sample_finding.id
    assert result.classification in ("true_positive", "false_positive", "needs_review")
    assert result.remediation.steps
    assert result.ticket.title
    assert len(result.citations) >= 0


@pytest.mark.integration
@pytest.mark.asyncio
async def test_sqli_classified_as_true_positive(sample_finding: Finding) -> None:
    result = await triage_finding(sample_finding, persist=False)
    assert result.classification == "true_positive"
    assert result.contextual_severity == "high"
