"""Parse Trivy JSON output."""

from __future__ import annotations

from typing import Any

from src.core.exceptions import ParserError
from src.schemas.finding import Finding, Severity

_SEVERITY_MAP: dict[str, Severity] = {
    "LOW": "low",
    "MEDIUM": "medium",
    "HIGH": "high",
    "CRITICAL": "critical",
    "UNKNOWN": "medium",
}


def parse_trivy_json(payload: dict[str, Any]) -> list[Finding]:
    """Parse Trivy vulnerability report."""
    results = payload.get("Results")
    if not isinstance(results, list):
        raise ParserError("Trivy payload missing 'Results' array")

    findings: list[Finding] = []
    for result in results:
        if not isinstance(result, dict):
            continue
        target = str(result.get("Target", "unknown"))
        vulns = result.get("Vulnerabilities") or []
        if not isinstance(vulns, list):
            continue
        for idx, vuln in enumerate(vulns):
            if not isinstance(vuln, dict):
                continue
            vid = str(vuln.get("VulnerabilityID", "UNKNOWN"))
            severity = _SEVERITY_MAP.get(str(vuln.get("Severity", "MEDIUM")).upper(), "medium")
            title = str(vuln.get("Title", vid))
            pkg = str(vuln.get("PkgName", ""))
            finding_id = f"trivy-{vid}-{target}-{pkg}-{idx}"
            findings.append(
                Finding(
                    id=finding_id,
                    tool="trivy",
                    severity=severity,
                    rule_id=vid,
                    file_path=target,
                    line=None,
                    code_snippet=pkg or None,
                    message=title,
                    cve=[vid] if vid.startswith("CVE-") else [],
                    raw=vuln,
                )
            )
    return findings
