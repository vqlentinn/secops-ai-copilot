#!/usr/bin/env python3
"""POST Semgrep (or other) JSON to the copilot ingest API."""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


def post_ingest(
    *,
    base_url: str,
    tool: str,
    payload: dict[str, Any],
    api_key: str | None,
    run_triage: bool,
    timeout_sec: int,
) -> dict[str, Any]:
    body = json.dumps(
        {"tool": tool, "payload": payload, "run_triage": run_triage},
    ).encode()
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["X-API-Key"] = api_key
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/api/v1/findings/ingest",
        data=body,
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
        return json.loads(resp.read().decode())


def main() -> int:
    parser = argparse.ArgumentParser(description="POST scanner JSON to copilot ingest")
    parser.add_argument("report", type=Path, help="Scanner JSON file (e.g. semgrep --json output)")
    parser.add_argument("--tool", default="semgrep", choices=["semgrep", "trivy", "gitleaks"])
    parser.add_argument("--url", default=os.environ.get("COPILOT_URL", "http://localhost:8000"))
    parser.add_argument("--api-key", default=os.environ.get("COPILOT_API_KEY", ""))
    parser.add_argument("--run-triage", action="store_true")
    parser.add_argument("--timeout", type=int, default=600)
    args = parser.parse_args()

    payload = json.loads(args.report.read_text())
    try:
        result = post_ingest(
            base_url=args.url,
            tool=args.tool,
            payload=payload,
            api_key=args.api_key or None,
            run_triage=args.run_triage,
            timeout_sec=args.timeout,
        )
    except urllib.error.HTTPError as exc:
        print(exc.read().decode(), file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"Connection failed: {exc}", file=sys.stderr)
        return 1

    n_findings = len(result.get("findings", []))
    n_triage = len(result.get("triage_results", []))
    print(f"OK — {n_findings} findings, {n_triage} triage results")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
