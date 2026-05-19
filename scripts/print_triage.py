#!/usr/bin/env python3
"""Print a human-readable triage report (CLI) or export Markdown."""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request


def fetch_triage(base_url: str, finding_id: str, api_key: str | None) -> dict:
    url = f"{base_url.rstrip('/')}/api/v1/triage/{finding_id}"
    headers = {"Accept": "application/json"}
    if api_key:
        headers["X-API-Key"] = api_key
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode())


def to_markdown(r: dict) -> str:
    rem = r.get("remediation") or {}
    ticket = r.get("ticket") or {}
    lines = [
        f"# Triage — {r['finding_id']}",
        "",
        f"- **Verdict:** {r['classification']}",
        f"- **Sévérité:** {r['contextual_severity']}",
        f"- **Exploitabilité:** {r['exploitability']}",
        f"- **Faux positif:** {r['false_positive_likelihood']:.0%}",
        "",
        "## Résumé",
        r.get("summary", ""),
        "",
        "## Citations",
    ]
    for c in r.get("citations") or []:
        lines.append(f"- [{c['collection']}] {c['source_id']}: {c['excerpt']}")
    lines.extend(["", "## Remédiation", rem.get("summary", "")])
    for i, step in enumerate(rem.get("steps") or [], 1):
        lines.append(f"{i}. {step}")
    if rem.get("code_patch_suggestion"):
        lines.extend(["", "```", rem["code_patch_suggestion"], "```"])
    lines.extend(["", "## Ticket Jira", f"**{ticket.get('title', '')}**", "", ticket.get("description", "")])
    for ac in ticket.get("acceptance_criteria") or []:
        lines.append(f"- {ac}")
    return "\n".join(lines) + "\n"


def to_text(r: dict) -> str:
    return to_markdown(r).replace("**", "").replace("# ", "").replace("## ", "\n---\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Afficher un rapport de triage")
    parser.add_argument("finding_id", help="ID du finding (voir ingest ou dashboard)")
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--api-key", default=None)
    parser.add_argument("-o", "--output", help="Fichier Markdown de sortie")
    parser.add_argument("--format", choices=("text", "markdown", "json"), default="text")
    args = parser.parse_args()

    try:
        data = fetch_triage(args.base_url, args.finding_id, args.api_key)
    except Exception as exc:
        print(f"Erreur: {exc}", file=sys.stderr)
        return 1

    if args.format == "json":
        out = json.dumps(data, indent=2, ensure_ascii=False)
    elif args.format == "markdown":
        out = to_markdown(data)
    else:
        out = to_text(data)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(out)
        print(f"Écrit: {args.output}")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
