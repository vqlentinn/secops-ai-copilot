"""Async repository for findings and triage results."""

from __future__ import annotations

import json
from typing import Any

from sqlalchemy import desc
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlmodel import SQLModel, select
from sqlmodel.ext.asyncio.session import AsyncSession

from src.core.config import Settings
from src.schemas.finding import Finding
from src.schemas.triage import TriageResult
from src.storage.models import FindingRecord, TriageRecord


class FindingRepository:
    """Persist findings and triage outcomes."""

    def __init__(self, settings: Settings) -> None:
        self._engine: AsyncEngine = create_async_engine(settings.database_url, echo=False)
        self._initialized = False

    async def init_db(self) -> None:
        if self._initialized:
            return
        async with self._engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.create_all)
        self._initialized = True

    async def save_finding(self, finding: Finding) -> None:
        await self.init_db()
        record = FindingRecord(
            id=finding.id,
            tool=finding.tool,
            severity=finding.severity,
            rule_id=finding.rule_id,
            file_path=finding.file_path,
            message=finding.message,
            payload_json=json.dumps(finding.raw),
        )
        async with AsyncSession(self._engine) as session:
            await session.merge(record)
            await session.commit()

    async def save_triage(self, result: TriageResult) -> int:
        await self.init_db()
        record = TriageRecord(
            finding_id=result.finding_id,
            result_json=result.model_dump_json(),
            classification=result.classification,
            contextual_severity=result.contextual_severity,
            cost_usd=result.metadata.cost_usd,
        )
        async with AsyncSession(self._engine) as session:
            session.add(record)
            await session.commit()
            await session.refresh(record)
            return record.id or 0

    async def get_finding(self, finding_id: str) -> Finding | None:
        await self.init_db()
        async with AsyncSession(self._engine) as session:
            row = await session.get(FindingRecord, finding_id)
            if not row:
                return None
            raw: dict[str, Any] = json.loads(row.payload_json) if row.payload_json else {}
            return Finding(
                id=row.id,
                tool=row.tool,  # type: ignore[arg-type]
                severity=row.severity,  # type: ignore[arg-type]
                rule_id=row.rule_id,
                file_path=row.file_path,
                message=row.message,
                raw=raw,
            )

    async def get_latest_triage(self, finding_id: str) -> TriageResult | None:
        await self.init_db()
        async with AsyncSession(self._engine) as session:
            stmt = (
                select(TriageRecord)
                .where(TriageRecord.finding_id == finding_id)
                .order_by(desc(TriageRecord.created_at))
            )
            result = await session.exec(stmt)
            row = result.first()
            if not row:
                return None
            return TriageResult.model_validate_json(row.result_json)

    async def list_recent_triages(self, *, limit: int = 50) -> list[tuple[TriageRecord, Finding | None]]:
        """Return recent triage rows with optional linked finding metadata."""
        await self.init_db()
        async with AsyncSession(self._engine) as session:
            stmt = select(TriageRecord).order_by(desc(TriageRecord.created_at)).limit(limit)
            result = await session.exec(stmt)
            rows = list(result.all())
        items: list[tuple[TriageRecord, Finding | None]] = []
        for row in rows:
            finding = await self.get_finding(row.finding_id)
            items.append((row, finding))
        return items
