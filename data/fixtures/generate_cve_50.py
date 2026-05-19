#!/usr/bin/env python3
"""Expand cve_sample.json to 50 entries."""
import json
from pathlib import Path

OUT = Path(__file__).parent / "cve_sample.json"
CWES = ["CWE-89", "CWE-79", "CWE-502", "CWE-798", "CWE-22", "CWE-918", "CWE-287"]
SUMMARIES = [
    "SQL injection vulnerability",
    "Cross-site scripting",
    "Remote code execution",
    "Hardcoded credentials",
    "Path traversal",
    "SSRF in HTTP client",
    "Authentication bypass",
]

items = []
for i in range(1, 51):
    items.append(
        {
            "id": f"CVE-2024-{i:04d}",
            "summary": f"{SUMMARIES[i % len(SUMMARIES)]} in component {i}.",
            "cvss": round(4.0 + (i % 6) * 1.1, 1),
            "cwe": CWES[i % len(CWES)],
        }
    )
OUT.write_text(json.dumps(items, indent=2) + "\n")
print(f"Wrote {len(items)} CVEs to {OUT}")
