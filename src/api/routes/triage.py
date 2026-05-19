"""Triage query endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from src.agent.service import triage_finding
from src.api.deps import SettingsDep, verify_api_key
from src.core.deps import get_container
from src.schemas.finding import Finding
from src.schemas.triage import TriageResult

router = APIRouter(prefix="/api/v1/triage", dependencies=[Depends(verify_api_key)])


@router.post("/run", response_model=TriageResult)
async def run_triage_on_finding(finding: Finding, settings: SettingsDep) -> TriageResult:
    """Run triage on a single normalized finding."""
    return await triage_finding(finding, persist=True)


@router.get("/lookup", response_model=TriageResult)
async def get_triage_by_query(finding_id: str) -> TriageResult:
    """Get latest triage by query param (ids with special characters)."""
    return await get_triage_result(finding_id)


@router.get("/{finding_id:path}", response_model=TriageResult)
async def get_triage_result(finding_id: str) -> TriageResult:
    """Get latest triage result for a finding."""
    container = get_container()
    result = await container.repository.get_latest_triage(finding_id)
    if not result:
        raise HTTPException(status_code=404, detail="Triage result not found")
    return result
