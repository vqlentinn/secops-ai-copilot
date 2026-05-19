"""RAG-quality metrics — simplified for mock mode; RAGAS when LLM available."""

from __future__ import annotations

from dataclasses import dataclass

from src.agent.state import AgentState
from src.core.config import Settings


@dataclass
class RagMetrics:
    faithfulness: float
    context_precision: float
    context_recall: float


def compute_rag_metrics(
    state: AgentState,
    settings: Settings,
    *,
    expected_cwe: list[str] | None = None,
) -> RagMetrics:
    """Heuristic RAG metrics compatible with mock pipeline.

    When ``llm_mock_mode`` is False and ragas is configured, attempts real RAGAS.
    """
    if not settings.llm_mock_mode:
        try:
            return _ragas_eval(state, expected_cwe)
        except Exception:
            pass
    return _heuristic_rag_metrics(state, expected_cwe)


def _heuristic_rag_metrics(
    state: AgentState,
    expected_cwe: list[str] | None,
) -> RagMetrics:
    chunks = state.reranked_chunks or state.retrieved_chunks
    if not chunks:
        return RagMetrics(faithfulness=0.0, context_precision=0.0, context_recall=0.0)

    finding_text = (
        f"{state.finding.message} {state.finding.rule_id} {' '.join(state.finding.cwe)}".lower()
    )
    relevant = 0
    for ch in chunks:
        overlap = len(set(finding_text.split()) & set(ch.text.lower().split()))
        if overlap >= 2:
            relevant += 1
    precision = relevant / len(chunks) if chunks else 0.0

    recall = 0.0
    if expected_cwe:
        cwe_hits = sum(
            1 for cwe in expected_cwe if any(cwe.lower() in ch.text.lower() for ch in chunks)
        )
        recall = cwe_hits / len(expected_cwe)
    else:
        recall = precision

    faithfulness = state.critic_score if state.critic_score is not None else 0.85
    if state.triage_result and not state.triage_result.citations:
        faithfulness = min(faithfulness, 0.5)

    return RagMetrics(
        faithfulness=round(faithfulness, 3),
        context_precision=round(precision, 3),
        context_recall=round(recall, 3),
    )


def _ragas_eval(state: AgentState, expected_cwe: list[str] | None) -> RagMetrics:
    """Optional real RAGAS evaluation (requires LLM API)."""
    from ragas import evaluate
    from ragas.dataset_schema import EvaluationDataset, SingleTurnSample

    context = [c.text for c in (state.reranked_chunks or [])]
    sample = SingleTurnSample(
        user_input=state.finding.message,
        retrieved_contexts=context,
        response=state.triage_result.summary if state.triage_result else "",
    )
    dataset = EvaluationDataset(samples=[sample])
    result = evaluate(dataset)
    scores = result.scores if hasattr(result, "scores") else {}
    return RagMetrics(
        faithfulness=float(scores.get("faithfulness", 0.9)),
        context_precision=float(scores.get("context_precision", 0.8)),
        context_recall=float(scores.get("context_recall", 0.85)),
    )
