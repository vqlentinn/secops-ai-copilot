"""Parse Semgrep SARIF/JSON output into normalized Finding models."""

from __future__ import annotations

from typing import Any

from src.core.exceptions import ParserError
from src.schemas.finding import Finding, Severity

_SEVERITY_MAP: dict[str, Severity] = {
    "INFO": "low",
    "WARNING": "medium",
    "ERROR": "high",
}


def _map_severity(level: str | None) -> Severity:
    if not level:
        return "medium"
    return _SEVERITY_MAP.get(level.upper(), "medium")


def parse_semgrep_json(payload: dict[str, Any]) -> list[Finding]:
    """Parse Semgrep JSON output into a list of Finding models.

    Args:
        payload: Raw Semgrep JSON (``results`` array format).

    Returns:
        Normalized findings.

    Raises:
        ParserError: If payload structure is invalid.
    """
    results = payload.get("results")
    if not isinstance(results, list):
        raise ParserError("Semgrep payload missing 'results' array")

    findings: list[Finding] = []
    for idx, item in enumerate(results):
        if not isinstance(item, dict):
            continue
        try:
            check_id = str(item.get("check_id", "unknown"))
            path = str(item.get("path", "unknown"))
            extra = item.get("extra") or {}
            if not isinstance(extra, dict):
                extra = {}
            message = str(extra.get("message", check_id))
            severity = _map_severity(extra.get("severity"))
            start = item.get("start") or {}
            line = start.get("line") if isinstance(start, dict) else None
            lines = extra.get("lines")
            metadata = extra.get("metadata") or {}
            cwe: list[str] = []
            if isinstance(metadata, dict):
                raw_cwe = metadata.get("cwe")
                if isinstance(raw_cwe, list):
                    cwe = [str(c) for c in raw_cwe]
                elif raw_cwe:
                    cwe = [str(raw_cwe)]

            safe_path = path.replace("/", "_")
            finding_id = f"semgrep-{check_id}-{safe_path}-{line or idx}"
            findings.append(
                Finding(
                    id=finding_id,
                    tool="semgrep",
                    severity=severity,
                    rule_id=check_id,
                    file_path=path,
                    line=int(line) if line is not None else None,
                    code_snippet=str(lines) if lines else None,
                    message=message,
                    cwe=cwe,
                    raw=item,
                )
            )
        except (TypeError, ValueError) as exc:
            raise ParserError(f"Invalid Semgrep result at index {idx}") from exc

    return findings
