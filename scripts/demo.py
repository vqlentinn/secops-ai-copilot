#!/usr/bin/env python3
"""Demo — ingest Semgrep sample and run full triage."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

from src.agent.service import triage_finding
from src.core.deps import reset_container
from src.core.logging import setup_logging
from src.parsers.semgrep import parse_semgrep_json


async def main() -> None:
    setup_logging()
    reset_container()
    sample = Path(__file__).parent.parent / "data" / "sample_findings" / "semgrep_sample.json"
    findings = parse_semgrep_json(json.loads(sample.read_text()))

    print(f"Ingested {len(findings)} findings from {sample.name}\n")
    for finding in findings:
        result = await triage_finding(finding, persist=False)
        print(f"[{finding.severity.upper()}] {finding.rule_id}")
        print("  Category      : (via graph)")
        print(f"  Classification: {result.classification}")
        print(f"  Severity      : {result.contextual_severity}")
        print(f"  Exploitability: {result.exploitability}")
        print(f"  Summary       : {result.summary[:120]}...")
        print(f"  Citations     : {len(result.citations)}")
        print(f"  Ticket        : {result.ticket.title}")
        print(f"  Cost (mock)   : ${result.metadata.cost_usd:.4f}")
        print()


if __name__ == "__main__":
    asyncio.run(main())
