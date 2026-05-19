"""Validate triage output — schema, citations, PII."""

from __future__ import annotations

from typing import Any

from src.agent.state import AgentState
from src.guardrails.pii import redact_pii


async def validate_output_node(state: AgentState) -> dict[str, Any]:
    triage = state.triage_result
    if not triage:
        return {"errors": state.errors + ["Missing triage_result"]}

    valid_source_ids = {c.source_id for c in state.reranked_chunks}
    invalid_citations = [c for c in triage.citations if c.source_id not in valid_source_ids]
    errors = list(state.errors)
    if invalid_citations and valid_source_ids:
        errors.append(f"Invalid citations: {[c.source_id for c in invalid_citations]}")

    summary = redact_pii(triage.summary)
    ticket_desc = redact_pii(triage.ticket.description)
    updated = triage.model_copy(
        update={
            "summary": summary,
            "ticket": triage.ticket.model_copy(update={"description": ticket_desc}),
        }
    )

    return {"triage_result": updated, "errors": errors}
