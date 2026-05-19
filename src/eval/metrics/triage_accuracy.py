"""Custom triage accuracy metrics."""

from __future__ import annotations

from dataclasses import dataclass

from src.eval.golden_dataset import GoldenCase
from src.schemas.triage import TriageResult


@dataclass
class TriageAccuracyResult:
    classification_accuracy: float
    severity_accuracy: float
    combined: float
    total: int
    classification_correct: int
    severity_correct: int


def compute_triage_accuracy(
    pairs: list[tuple[GoldenCase, TriageResult]],
    *,
    category: str | None = None,
) -> TriageAccuracyResult:
    """Compare predictions to golden expected labels."""
    cls_ok = 0
    sev_ok = 0
    total = len(pairs)
    for case, result in pairs:
        exp = case.expected
        if exp.classification and result.classification == exp.classification:
            cls_ok += 1
        if exp.contextual_severity and result.contextual_severity == exp.contextual_severity:
            sev_ok += 1
    cls_acc = cls_ok / total if total else 0.0
    sev_acc = sev_ok / total if total else 0.0
    combined = (cls_acc + sev_acc) / 2
    return TriageAccuracyResult(
        classification_accuracy=cls_acc,
        severity_accuracy=sev_acc,
        combined=combined,
        total=total,
        classification_correct=cls_ok,
        severity_correct=sev_ok,
    )
