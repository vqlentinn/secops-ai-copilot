"""High-level triage orchestration."""

from __future__ import annotations

import time

from src.agent.graph import run_triage
from src.agent.state import AgentState
from src.core.deps import get_container
from src.observability.langfuse_client import start_trace
from src.observability.metrics import TRIAGE_COST, TRIAGE_LATENCY, TRIAGE_REQUESTS
from src.schemas.finding import Finding
from src.schemas.triage import TriageResult


async def triage_finding(
    finding: Finding,
    *,
    tenant_id: str = "default",
    persist: bool = True,
) -> TriageResult:
    """Run full triage pipeline for a single finding."""
    container = get_container()
    container.ensure_seeded()

    if persist:
        await container.repository.save_finding(finding)

    trace = start_trace(
        "triage_finding",
        metadata={"finding_id": finding.id, "tool": finding.tool, "severity": finding.severity},
    )
    t0 = time.perf_counter()
    try:
        state = AgentState(finding=finding, tenant_id=tenant_id, trace_id=getattr(trace, "id", None))
        final = await run_triage(state)

        if not final.triage_result:
            raise RuntimeError("Triage completed without result")

        result = final.triage_result
        if result.metadata.langfuse_trace_id is None and getattr(trace, "id", None):
            result.metadata.langfuse_trace_id = str(trace.id)

        if persist:
            await container.repository.save_triage(result)

        elapsed = time.perf_counter() - t0
        TRIAGE_REQUESTS.inc()
        TRIAGE_LATENCY.observe(elapsed)
        TRIAGE_COST.inc(result.metadata.cost_usd)

        trace.update(
            output=result.model_dump(),
            metadata={"classification": result.classification, "cost_usd": result.metadata.cost_usd},
        )
        return result
    except Exception as exc:
        trace.update(metadata={"error": str(exc)})
        raise
    finally:
        if hasattr(trace, "end"):
            trace.end()
