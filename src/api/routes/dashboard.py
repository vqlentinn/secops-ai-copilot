"""Dashboard API and static UI."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse, HTMLResponse

from src.api.deps import verify_api_key
from src.core.deps import get_container
from src.schemas.dashboard import TriageListItem
from src.schemas.triage import TriageResult

router = APIRouter(tags=["dashboard"])
api_router = APIRouter(
    prefix="/api/v1/dashboard",
    dependencies=[Depends(verify_api_key)],
)

_STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@api_router.get("/triages", response_model=list[TriageListItem])
async def list_triages(limit: int = 50) -> list[TriageListItem]:
    """List recent triage results for the dashboard table."""
    container = get_container()
    rows = await container.repository.list_recent_triages(limit=min(limit, 200))
    items: list[TriageListItem] = []
    for record, finding in rows:
        triage = TriageResult.model_validate_json(record.result_json)
        items.append(
            TriageListItem(
                finding_id=triage.finding_id,
                tool=finding.tool if finding else None,
                rule_id=finding.rule_id if finding else None,
                file_path=finding.file_path if finding else None,
                message=finding.message if finding else None,
                classification=triage.classification,
                contextual_severity=triage.contextual_severity,
                exploitability=triage.exploitability,
                false_positive_likelihood=triage.false_positive_likelihood,
                summary=triage.summary,
                cost_usd=triage.metadata.cost_usd,
                created_at=record.created_at,
            )
        )
    return items


@router.get("/dashboard", response_class=HTMLResponse, include_in_schema=False)
async def dashboard_page() -> FileResponse:
    """Serve the triage dashboard (single-page app)."""
    path = _STATIC_DIR / "dashboard.html"
    return FileResponse(path, media_type="text/html; charset=utf-8")


router.include_router(api_router)
