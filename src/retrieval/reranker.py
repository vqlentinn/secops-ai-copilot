"""Rerank retrieved chunks — mock keyword overlap or bge-reranker cross-encoder."""

from __future__ import annotations

from typing import Protocol

from src.core.config import Settings
from src.schemas.retrieval import RetrievedChunk


class Reranker(Protocol):
    def rerank(self, query: str, chunks: list[RetrievedChunk], top_k: int) -> list[RetrievedChunk]:
        ...


class MockReranker:
    """Keyword overlap reranker for dev without GPU."""

    def rerank(self, query: str, chunks: list[RetrievedChunk], top_k: int) -> list[RetrievedChunk]:
        q_tokens = set(query.lower().split())
        scored: list[tuple[float, RetrievedChunk]] = []
        for ch in chunks:
            overlap = len(q_tokens & set(ch.text.lower().split()))
            scored.append((overlap + ch.score, ch))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [c for _, c in scored[:top_k]]


class CrossEncoderReranker:
    """BAAI/bge-reranker-v2-m3 cross-encoder."""

    def __init__(self, settings: Settings) -> None:
        from sentence_transformers import CrossEncoder

        self._model = CrossEncoder(
            settings.reranker_model,
            device=settings.embedding_device,
            trust_remote_code=True,
        )

    def rerank(self, query: str, chunks: list[RetrievedChunk], top_k: int) -> list[RetrievedChunk]:
        if not chunks:
            return []
        pairs = [[query, c.text] for c in chunks]
        scores = self._model.predict(pairs, show_progress_bar=False)
        ranked = sorted(zip(scores, chunks, strict=True), key=lambda x: float(x[0]), reverse=True)
        result: list[RetrievedChunk] = []
        for score, ch in ranked[:top_k]:
            result.append(ch.model_copy(update={"score": float(score)}))
        return result


def build_reranker(settings: Settings, *, lazy: bool = True) -> Reranker:
    use_mock = settings.embedding_mock_mode or not settings.reranker_enabled
    if use_mock:
        return MockReranker()
    if lazy:
        from src.retrieval.lazy_models import LazyReranker

        return LazyReranker(settings)
    return CrossEncoderReranker(settings)
