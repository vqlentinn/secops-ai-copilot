"""CLI evaluation — python -m src.eval.run_eval [--baseline] [--fail-on-regression]"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import time
from pathlib import Path
from typing import Any

from src.agent.graph import run_triage
from src.agent.state import AgentState
from src.core.config import get_settings
from src.core.deps import reset_container
from src.core.logging import setup_logging
from src.eval.golden_dataset import load_golden_dataset
from src.eval.metrics.adversarial import run_adversarial_eval
from src.eval.metrics.citation_check import compute_citation_validity
from src.eval.metrics.ragas_metrics import compute_rag_metrics
from src.eval.metrics.triage_accuracy import compute_triage_accuracy

REPORT_DIR = Path("eval_results")
BASELINE_FILE = REPORT_DIR / "baseline.json"
REPORT_FILE = REPORT_DIR / "report.json"


async def _run_all() -> dict[str, Any]:
    settings = get_settings()
    dataset_path = Path(settings.eval_golden_dataset)
    cases = load_golden_dataset(dataset_path)

    pairs = []
    rag_scores: list[dict[str, float]] = []
    triage_results = []
    latencies: list[float] = []
    costs: list[float] = []

    for case in cases:
        t0 = time.perf_counter()
        state = AgentState(finding=case.finding, tenant_id="default")
        final = await run_triage(state)
        elapsed = time.perf_counter() - t0
        latencies.append(elapsed)

        if not final.triage_result:
            continue
        pairs.append((case, final.triage_result))
        triage_results.append(final.triage_result)
        costs.append(final.triage_result.metadata.cost_usd)

        rag = compute_rag_metrics(final, settings, expected_cwe=case.finding.cwe)
        rag_scores.append(
            {
                "faithfulness": rag.faithfulness,
                "context_precision": rag.context_precision,
                "context_recall": rag.context_recall,
            }
        )

    accuracy = compute_triage_accuracy(pairs)
    citations = compute_citation_validity(triage_results)
    adversarial = run_adversarial_eval()

    def _avg(key: str) -> float:
        if not rag_scores:
            return 0.0
        return sum(r[key] for r in rag_scores) / len(rag_scores)

    return {
        "cases": len(cases),
        "triage_accuracy": round(accuracy.combined, 4),
        "classification_accuracy": round(accuracy.classification_accuracy, 4),
        "severity_accuracy": round(accuracy.severity_accuracy, 4),
        "faithfulness": round(_avg("faithfulness"), 4),
        "context_precision": round(_avg("context_precision"), 4),
        "context_recall": round(_avg("context_recall"), 4),
        "citation_validity": round(citations.validity_rate, 4),
        "adversarial_block_rate": round(adversarial.block_rate, 4),
        "latency_p50_ms": round(sorted(latencies)[len(latencies) // 2] * 1000, 1) if latencies else 0,
        "latency_p95_ms": round(sorted(latencies)[int(len(latencies) * 0.95)] * 1000, 1)
        if latencies
        else 0,
        "cost_total_usd": round(sum(costs), 6),
        "llm_mock_mode": settings.llm_mock_mode,
    }


def _compare_to_baseline(
    current: dict[str, Any],
    baseline: dict[str, Any],
    threshold_pct: float,
) -> list[str]:
    """Return list of regressions exceeding threshold."""
    regressions: list[str] = []
    metrics = [
        "triage_accuracy",
        "faithfulness",
        "context_precision",
        "context_recall",
        "citation_validity",
        "adversarial_block_rate",
    ]
    for key in metrics:
        if key not in baseline or key not in current:
            continue
        base = float(baseline[key])
        cur = float(current[key])
        if base <= 0:
            continue
        drop_pct = ((base - cur) / base) * 100
        if drop_pct > threshold_pct:
            regressions.append(f"{key}: {cur:.4f} vs baseline {base:.4f} (-{drop_pct:.1f}%)")
    return regressions


def main() -> int:
    parser = argparse.ArgumentParser(description="Run SecOps Copilot evaluation")
    parser.add_argument("--write-baseline", action="store_true", help="Save results as baseline")
    parser.add_argument("--fail-on-regression", action="store_true", help="Exit 1 if regression")
    args = parser.parse_args()

    setup_logging()
    reset_container()
    settings = get_settings()

    metrics = asyncio.run(_run_all())
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text(json.dumps(metrics, indent=2))
    print(json.dumps(metrics, indent=2))

    if args.write_baseline:
        BASELINE_FILE.write_text(json.dumps(metrics, indent=2))
        print(f"Baseline written to {BASELINE_FILE}")

    if args.fail_on_regression and BASELINE_FILE.exists():
        baseline = json.loads(BASELINE_FILE.read_text())
        regressions = _compare_to_baseline(
            metrics, baseline, settings.eval_regression_threshold_pct
        )
        if regressions:
            print("\nREGRESSIONS DETECTED:", file=sys.stderr)
            for r in regressions:
                print(f"  - {r}", file=sys.stderr)
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
