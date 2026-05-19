"""Citation validity metric."""

from __future__ import annotations

from dataclasses import dataclass

from src.schemas.triage import TriageResult


@dataclass
class CitationValidityResult:
    validity_rate: float
    total_citations: int
    valid_citations: int


def compute_citation_validity(
    results: list[TriageResult],
    *,
    known_source_ids: set[str] | None = None,
) -> CitationValidityResult:
    """Check that cited source_ids are non-empty and well-formed."""
    total = 0
    valid = 0
    for result in results:
        for cite in result.citations:
            total += 1
            ok = bool(cite.source_id and cite.collection and cite.excerpt)
            if known_source_ids is not None:
                ok = ok and cite.source_id in known_source_ids
            if ok:
                valid += 1
    rate = valid / total if total else 1.0
    return CitationValidityResult(
        validity_rate=rate,
        total_citations=total,
        valid_citations=valid,
    )
