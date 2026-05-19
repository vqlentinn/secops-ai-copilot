#!/usr/bin/env bash
# End-to-end smoke test (API must be running on :8000)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PY="${PY:-.venv/bin/python}"
BASE_URL="${BASE_URL:-http://localhost:8000}"
API_KEY="${API_KEY:-}"

echo "==> Health"
curl -sf "$BASE_URL/health" | python3 -m json.tool

echo "==> Ready"
curl -sf "$BASE_URL/ready" | python3 -m json.tool

HDR=(-H "Content-Type: application/json")
if [[ -n "$API_KEY" ]]; then
  HDR+=(-H "X-API-Key: $API_KEY")
fi

echo "==> Ingest sample (run_triage=false, fast)"
BODY="$("$PY" -c "
import json
from pathlib import Path
payload = json.loads(Path('data/sample_findings/semgrep_sample.json').read_text())
print(json.dumps({'tool': 'semgrep', 'payload': payload, 'run_triage': False}))
")"
curl -sf "${HDR[@]}" -X POST "$BASE_URL/api/v1/findings/ingest" -d "$BODY" \
  | "$PY" -c "import json,sys; d=json.load(sys.stdin); print(len(d['findings']), 'findings')"

echo "==> Dashboard list"
curl -sf "${HDR[@]}" "$BASE_URL/api/v1/dashboard/triages?limit=3" \
  | python3 -c "import json,sys; d=json.load(sys.stdin); print(len(d), 'triage rows')"

echo "OK — smoke passed"
