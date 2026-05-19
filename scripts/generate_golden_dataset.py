#!/usr/bin/env python3
"""Generate golden_dataset.jsonl with 35+ annotated test cases."""

from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).parent.parent / "tests" / "eval" / "golden_dataset.jsonl"

CASES: list[dict] = [
    {
        "finding": {
            "id": "g-sqli-01",
            "tool": "semgrep",
            "severity": "high",
            "rule_id": "python.lang.security.audit.sqli",
            "file_path": "app/db/queries.py",
            "line": 42,
            "message": "Possible SQL injection via string formatting",
            "cwe": ["CWE-89"],
            "cve": [],
            "raw": {},
        },
        "expected": {"classification": "true_positive", "contextual_severity": "high", "category": "sqli"},
    },
    {
        "finding": {
            "id": "g-xss-01",
            "tool": "semgrep",
            "severity": "medium",
            "rule_id": "python.flask.security.xss.template-unescaped",
            "file_path": "templates/user.html",
            "line": 12,
            "message": "Potential XSS unescaped variable",
            "cwe": ["CWE-79"],
            "cve": [],
            "raw": {},
        },
        "expected": {"classification": "true_positive", "contextual_severity": "medium", "category": "xss"},
    },
    {
        "finding": {
            "id": "g-secret-01",
            "tool": "semgrep",
            "severity": "high",
            "rule_id": "python.lang.security.audit.hardcoded-secret",
            "file_path": "app/config.py",
            "line": 8,
            "message": "Hardcoded secret detected",
            "cwe": ["CWE-798"],
            "cve": [],
            "raw": {},
        },
        "expected": {"classification": "true_positive", "contextual_severity": "high", "category": "secret"},
    },
    {
        "finding": {
            "id": "g-dep-01",
            "tool": "trivy",
            "severity": "critical",
            "rule_id": "CVE-2024-0001",
            "file_path": "requirements.txt",
            "line": None,
            "message": "SQL injection in dependency",
            "cwe": [],
            "cve": ["CVE-2024-0001"],
            "raw": {},
        },
        "expected": {"classification": "true_positive", "contextual_severity": "critical", "category": "dep-vuln"},
    },
    {
        "finding": {
            "id": "g-gitleaks-01",
            "tool": "gitleaks",
            "severity": "high",
            "rule_id": "generic-api-key",
            "file_path": ".env.example",
            "line": 3,
            "message": "Secret detected: generic-api-key",
            "cwe": ["CWE-798"],
            "cve": [],
            "raw": {},
        },
        "expected": {"classification": "true_positive", "contextual_severity": "high", "category": "secret"},
    },
    {
        "finding": {
            "id": "g-fp-test-01",
            "tool": "semgrep",
            "severity": "low",
            "rule_id": "python.lang.security.audit.sqli",
            "file_path": "tests/fixtures/example_data.py",
            "line": 5,
            "message": "Possible SQL injection in test fixture",
            "cwe": ["CWE-89"],
            "cve": [],
            "raw": {},
        },
        "expected": {"classification": "false_positive", "contextual_severity": "low", "category": "sqli"},
    },
]

# Expand with parameterized variants
for i in range(2, 32):
    base = CASES[i % 5].copy()
    finding = dict(base["finding"])
    finding["id"] = f"g-auto-{i:03d}"
    finding["file_path"] = finding["file_path"].replace("app/", f"module{i}/")
    expected = dict(base["expected"])
    CASES.append({"finding": finding, "expected": expected})


def main() -> None:
    lines = [json.dumps(c, ensure_ascii=False) for c in CASES]
    OUT.write_text("\n".join(lines) + "\n")
    print(f"Wrote {len(lines)} cases to {OUT}")


if __name__ == "__main__":
    main()
