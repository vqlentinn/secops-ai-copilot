"""Parse Gitleaks JSON output."""

from __future__ import annotations

from typing import Any

from src.core.exceptions import ParserError
from src.schemas.finding import Finding


def parse_gitleaks_json(payload: list[Any] | dict[str, Any]) -> list[Finding]:
    """Parse Gitleaks findings (array or wrapped)."""
    items: list[Any]
    if isinstance(payload, list):
        items = payload
    elif isinstance(payload, dict):
        items = payload.get("findings") or payload.get("results") or []
        if not isinstance(items, list):
            raise ParserError("Gitleaks payload has no findings array")
    else:
        raise ParserError("Invalid Gitleaks payload type")

    findings: list[Finding] = []
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            continue
        rule = str(item.get("RuleID", item.get("rule", "secret")))
        file_path = str(item.get("File", item.get("file", "unknown")))
        line = item.get("StartLine", item.get("line"))
        secret = item.get("Secret", item.get("match", ""))
        finding_id = f"gitleaks-{rule}-{file_path}-{line or idx}"
        findings.append(
            Finding(
                id=finding_id,
                tool="gitleaks",
                severity="high",
                rule_id=rule,
                file_path=file_path,
                line=int(line) if line is not None else None,
                code_snippet=str(secret)[:80] if secret else None,
                message=f"Secret detected: {rule}",
                cwe=["CWE-798"],
                raw=item,
            )
        )
    return findings
