.PHONY: help install dev dev-real lint typecheck test test-all check smoke up up-full down seed demo print-triage eval eval-baseline

help:
	@echo "SecOps AI Copilot — available targets:"
	@echo "  make install      — install deps with uv"
	@echo "  make dev          — API mock (memory RAG)"
	@echo "  make dev-real     — API + Qdrant + seed"
	@echo "  make check        — config + service preflight"
	@echo "  make smoke        — E2E smoke (API must run)"
	@echo "  make lint         — ruff check + format"
	@echo "  make typecheck    — mypy"
	@echo "  make test         — pytest unit"
	@echo "  make demo         — ingest sample + triage"
	@echo "  make up / down    — docker compose"

install:
	uv sync --all-extras

dev:
	uv run uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

lint:
	uv run ruff check src tests
	uv run ruff format --check src tests

typecheck:
	uv run mypy src

test:
	uv run pytest tests/unit -v --cov=src --cov-report=term-missing

test-all:
	uv run pytest tests -v

eval:
	.venv/bin/python scripts/generate_golden_dataset.py
	.venv/bin/python -m src.eval.run_eval

eval-baseline:
	.venv/bin/python scripts/generate_golden_dataset.py
	.venv/bin/python -m src.eval.run_eval --write-baseline

up:
	docker compose up -d qdrant

up-full:
	docker compose --profile full up -d

down:
	docker compose --profile full down

seed:
	.venv/bin/python -c "from src.core.deps import get_container; get_container().ensure_seeded(); print('Knowledge base seeded.')"

seed-qdrant:
	docker compose up -d qdrant
	@echo "Waiting for Qdrant..."
	@sleep 3
	EMBEDDING_MOCK_MODE=false VECTOR_STORE_BACKEND=qdrant \
		.venv/bin/python scripts/seed_qdrant.py --recreate

seed-qdrant-quick:
	docker compose up -d qdrant
	@sleep 2
	EMBEDDING_MOCK_MODE=false VECTOR_STORE_BACKEND=qdrant QDRANT_RECREATE_COLLECTIONS=true \
		.venv/bin/python scripts/seed_qdrant.py

dev-real:
	@test -f .env || cp .env.real.example .env
	docker compose up -d qdrant
	$(MAKE) seed-qdrant-quick
	EMBEDDING_MOCK_MODE=false VECTOR_STORE_BACKEND=qdrant \
		.venv/bin/uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

demo:
	.venv/bin/python scripts/demo.py

print-triage:
	@test -n "$(ID)" || (echo "Usage: make print-triage ID=<finding_id>"; exit 1)
	.venv/bin/python scripts/print_triage.py "$(ID)" --format markdown

check:
	@chmod +x scripts/check.sh scripts/smoke.sh 2>/dev/null || true
	./scripts/check.sh

smoke:
	@chmod +x scripts/smoke.sh
	./scripts/smoke.sh

ingest-file:
	@test -n "$(FILE)" || (echo "Usage: make ingest-file FILE=path/to/report.json [TRIAGE=1]"; exit 1)
	.venv/bin/python scripts/post_ingest.py "$(FILE)" $(if $(TRIAGE),--run-triage,)
