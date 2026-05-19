"""Generate remediation and Jira ticket draft."""

from __future__ import annotations

from typing import Any, Literal, cast

from src.agent.prompts.remediation import REMEDIATION_SYSTEM, REMEDIATION_USER_TEMPLATE
from src.agent.state import AgentState
from src.core.deps import get_container
from src.llm.normalize import as_str_list, get_str
from src.llm.router import primary_model
from src.schemas.finding import Severity
from src.schemas.triage import (
    Citation,
    Exploitability,
    JiraTicketDraft,
    RemediationPlan,
    TriageClassification,
    TriageMetadata,
    TriageResult,
)


def _format_context(state: AgentState) -> str:
    return "\n".join(f"- [{c.collection}] {c.text[:300]}" for c in state.reranked_chunks)


async def generate_remediation_node(state: AgentState) -> dict[str, Any]:
    container = get_container()
    llm = container.get_llm()
    f = state.finding
    analysis = state.analysis
    user = REMEDIATION_USER_TEMPLATE.format(
        finding=f.model_dump_json(),
        analysis=analysis.model_dump_json() if analysis else "{}",
        context=_format_context(state),
    )
    data = await llm.complete_json(
        model=primary_model(container.settings),
        system=REMEDIATION_SYSTEM,
        user=user,
        finding=f,
        mock_key="remediation",
    )

    citations = [
        Citation(
            source_id=c.source_id,
            collection=cast(
                Literal["cve_kb", "owasp_kb", "internal_policies"],
                c.collection,
            ),
            excerpt=c.text[:200],
            point_id=c.point_id,
        )
        for c in state.reranked_chunks[:5]
    ]

    classification: TriageClassification = "needs_review"
    if analysis:
        fp = analysis.false_positive_likelihood
        if fp >= 0.5:
            classification = "false_positive"
        elif fp < 0.35:
            classification = "true_positive"

    tracker = container._tracker
    metadata = TriageMetadata(
        model_primary=primary_model(container.settings),
        model_classify=container.settings.litellm_model_classify,
        tokens_in=tracker.tokens_in if tracker else 0,
        tokens_out=tracker.tokens_out if tracker else 0,
        cost_usd=tracker.cost_usd if tracker else 0.0,
    )

    severity = cast(
        Severity,
        (analysis.contextual_severity if analysis else f.severity),
    )
    exploit = cast(
        Exploitability,
        (analysis.exploitability if analysis else "medium"),
    )

    triage = TriageResult(
        finding_id=f.id,
        classification=classification,
        contextual_severity=severity,
        false_positive_likelihood=analysis.false_positive_likelihood if analysis else 0.5,
        exploitability=exploit,
        summary=analysis.summary if analysis else data.get("remediation_summary", ""),
        citations=citations,
        remediation=RemediationPlan(
            summary=get_str(data, "remediation_summary"),
            steps=as_str_list(data.get("steps", [])),
            code_patch_suggestion=data.get("code_patch_suggestion"),
            references=as_str_list(data.get("references", [])),
        ),
        ticket=JiraTicketDraft(
            title=get_str(data, "ticket_title", f"[Security] {f.rule_id}"),
            description=get_str(data, "ticket_description", f.message),
            acceptance_criteria=as_str_list(data.get("acceptance_criteria", [])),
            labels=as_str_list(data.get("labels", ["security"])),
        ),
        metadata=metadata,
    )
    return {"triage_result": triage}
