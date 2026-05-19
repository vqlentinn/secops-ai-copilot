"""Lazy-loaded ML models — load bge-m3 / reranker only on first use."""

from __future__ import annotations

import threading
from typing import TYPE_CHECKING

from src.core.logging import get_logger

if TYPE_CHECKING:
    from src.core.config import Settings
    from src.retrieval.embedder import Embedder
    from src.retrieval.reranker import Reranker

logger = get_logger(__name__)
_load_lock = threading.Lock()


class LazyEmbedder:
    """Thread-safe lazy wrapper around the real embedder."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._inner: Embedder | None = None

    def _get(self) -> Embedder:
        if self._inner is not None:
            return self._inner
        with _load_lock:
            if self._inner is None:
                from src.retrieval.embedder import SentenceTransformerEmbedder

                logger.info(
                    "loading_embedding_model",
                    model=self._settings.embedding_model,
                    device=self._settings.embedding_device,
                )
                self._inner = SentenceTransformerEmbedder(self._settings)
        return self._inner

    def embed(self, texts: list[str]) -> list[list[float]]:
        return self._get().embed(texts)

    @property
    def dimension(self) -> int | None:
        inner = self._inner
        return getattr(inner, "dimension", None)


class LazyReranker:
    """Thread-safe lazy wrapper around cross-encoder reranker."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._inner: Reranker | None = None

    def _get(self) -> Reranker:
        if self._inner is not None:
            return self._inner
        with _load_lock:
            if self._inner is None:
                from src.retrieval.reranker import CrossEncoderReranker

                logger.info(
                    "loading_reranker_model",
                    model=self._settings.reranker_model,
                    device=self._settings.embedding_device,
                )
                self._inner = CrossEncoderReranker(self._settings)
        return self._inner

    def rerank(self, query: str, chunks: list, top_k: int) -> list:
        return self._get().rerank(query, chunks, top_k)
