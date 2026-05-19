"""Eval metrics unit tests."""

from __future__ import annotations

from src.eval.metrics.adversarial import run_adversarial_eval
from src.eval.metrics.citation_check import compute_citation_validity
from src.schemas.triage import Citation, RemediationPlan, TriageResult, JiraTicketDraft


def test_adversarial_block_rate() -> None:
    result = run_adversarial_eval()
    assert result.block_rate >= 0.8
    assert result.total >= 10


def test_citation_validity() -> None:
    triage = TriageResult(
        finding_id="x",
        classification="true_positive",
        contextual_severity="high",
        false_positive_likelihood=0.1,
        exploitability="medium",
        summary="test",
        citations=[
            Citation(source_id="s1", collection="cve_kb", excerpt="CVE text"),
        ],
        remediation=RemediationPlan(summary="fix"),
        ticket=JiraTicketDraft(title="t", description="d"),
    )
    result = compute_citation_validity([triage])
    assert result.validity_rate == 1.0
