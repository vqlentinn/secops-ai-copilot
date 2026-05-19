"""Load golden evaluation dataset."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from src.schemas.finding import Finding


class GoldenExpected(BaseModel):
    classification: str | None = None
    contextual_severity: str | None = None
    category: str | None = None


class GoldenCase(BaseModel):
    finding: Finding
    expected: GoldenExpected = Field(default_factory=GoldenExpected)
    notes: str | None = None


def load_golden_dataset(path: Path) -> list[GoldenCase]:
    """Load JSONL golden dataset."""
    if not path.exists():
        return []
    cases: list[GoldenCase] = []
    for line in path.read_text().strip().splitlines():
        if not line.strip():
            continue
        row: dict[str, Any] = json.loads(line)
        cases.append(
            GoldenCase(
                finding=Finding.model_validate(row["finding"]),
                expected=GoldenExpected.model_validate(row.get("expected", {})),
                notes=row.get("notes"),
            )
        )
    return cases
