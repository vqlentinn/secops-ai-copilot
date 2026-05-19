"""Health endpoints."""

from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app)


def test_liveness() -> None:
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_readiness_mock_mode() -> None:
    r = client.get("/ready")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] in ("ok", "degraded")
    assert "checks" in body
