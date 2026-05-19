"""API integration tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient
from src.api.main import create_app


@pytest.fixture
def semgrep_payload() -> dict:
    path = Path(__file__).parent.parent.parent / "data" / "sample_findings" / "semgrep_sample.json"
    return json.loads(path.read_text())


@pytest.mark.integration
@pytest.mark.asyncio
async def test_health() -> None:
    app = create_app()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_ingest_semgrep(semgrep_payload: dict, api_key_headers: dict[str, str]) -> None:
    app = create_app()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/v1/findings/ingest",
            json={"tool": "semgrep", "payload": semgrep_payload, "run_triage": True},
            headers=api_key_headers,
        )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["findings"]) == 3
    assert len(data["triage_results"]) == 3
