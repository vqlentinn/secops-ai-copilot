"""Findings ingestion endpoints."""

from __future__ import annotations

from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from src.agent.service import triage_finding
from src.api.deps import SettingsDep, verify_api_key
from src.core.exceptions import GuardrailViolationError, ParserError
from src.guardrails.injection import is_prompt_injection, sanitize_user_input
from src.guardrails.pii import contains_pii
from src.parsers.gitleaks import parse_gitleaks_json
from src.parsers.semgrep import parse_semgrep_json
from src.parsers.trivy import parse_trivy_json
from src.schemas.finding import Finding
from src.schemas.triage import TriageResult

router = APIRouter(prefix="/api/v1/findings", dependencies=[Depends(verify_api_key)])


class IngestRequest(BaseModel):
    tool: Literal["semgrep", "trivy", "gitleaks"]
    payload: dict[str, Any]
    run_triage: bool = True
    tenant_id: str = "default"


class IngestResponse(BaseModel):
    findings: list[Finding]
    triage_results: list[TriageResult] = Field(default_factory=list)


def _parse(tool: str, payload: dict[str, Any]) -> list[Finding]:
    if tool == "semgrep":
        return parse_semgrep_json(payload)
    if tool == "trivy":
        return parse_trivy_json(payload)
    if tool == "gitleaks":
        return parse_gitleaks_json(payload)
    raise HTTPException(status_code=400, detail=f"Unsupported tool: {tool}")


def _guard_finding(f: Finding, settings: SettingsDep) -> None:
    blob = sanitize_user_input(f"{f.message} {f.code_snippet or ''}")
    if settings.presidio_enabled and contains_pii(blob):
        raise GuardrailViolationError("PII detected in finding", violation_type="pii")
    if settings.prompt_injection_enabled and is_prompt_injection(blob):
        raise GuardrailViolationError(
            "Prompt injection pattern detected", violation_type="injection"
        )


@router.post("/ingest", response_model=IngestResponse)
async def ingest_findings(body: IngestRequest, settings: SettingsDep) -> IngestResponse:
    """Ingest scanner JSON and optionally run triage."""
    try:
        findings = _parse(body.tool, body.payload)
    except ParserError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    for f in findings:
        _guard_finding(f, settings)

    triage_results: list[TriageResult] = []
    if body.run_triage:
        for f in findings:
            triage_results.append(
                await triage_finding(f, tenant_id=body.tenant_id, persist=True)
            )

    return IngestResponse(findings=findings, triage_results=triage_results)
