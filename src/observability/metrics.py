"""Prometheus metrics."""

from __future__ import annotations

from prometheus_client import Counter, Histogram, generate_latest

TRIAGE_REQUESTS = Counter("secops_triage_requests_total", "Total triage requests")
TRIAGE_LATENCY = Histogram("secops_triage_latency_seconds", "Triage latency")
TRIAGE_COST = Counter("secops_triage_cost_usd_total", "Accumulated LLM cost USD")


def metrics_payload() -> bytes:
    return generate_latest()
