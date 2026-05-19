#!/usr/bin/env bash
# Pre-flight checks (config + optional services)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PY="${PY:-.venv/bin/python}"
if [[ ! -x "$PY" ]]; then
  echo "Missing venv — run: make install"
  exit 1
fi

echo "==> Config"
"$PY" -c "
from src.core.config import get_settings
s = get_settings()
print('  env:', s.app_env)
print('  llm:', s.llm_backend, '(mock=' + str(s.llm_mock_mode) + ')')
print('  vector:', s.vector_store_backend)
print('  embedding mock:', s.embedding_mock_mode)
"

echo "==> Qdrant (if configured)"
if grep -q '^VECTOR_STORE_BACKEND=qdrant' .env 2>/dev/null; then
  curl -sf http://localhost:6333/healthz >/dev/null && echo "  qdrant: ok" || echo "  qdrant: DOWN (docker compose up -d qdrant)"
else
  echo "  qdrant: skipped (memory backend)"
fi

echo "==> Ollama (if configured)"
if grep -q 'ollama/' .env 2>/dev/null && ! grep -q '^LLM_MOCK_MODE=true' .env 2>/dev/null; then
  curl -sf http://localhost:11434/api/tags >/dev/null && echo "  ollama: ok" || echo "  ollama: DOWN (ollama serve)"
else
  echo "  ollama: skipped"
fi

echo "OK — check complete"
