"""Application-wide dependency container."""

from __future__ import annotations

from dataclasses import dataclass, field

from src.core.config import Settings, get_settings
from src.ingestion.seed import seed_knowledge_base
from src.llm.client import LLMClient
from src.llm.cost_tracker import CostTracker
from src.retrieval.embedder import build_embedder
from src.retrieval.qdrant_utils import wait_for_qdrant
from src.retrieval.reranker import Reranker, build_reranker
from src.retrieval.vector_store import VectorStore, build_vector_store
from src.storage.repository import FindingRepository


@dataclass
class AppContainer:
    settings: Settings
    vector_store: VectorStore
    reranker: Reranker
    repository: FindingRepository
    _llm: LLMClient | None = field(default=None, repr=False)
    _tracker: CostTracker | None = field(default=None, repr=False)
    seeded: bool = False

    def get_llm(self) -> LLMClient:
        if self._llm is None:
            self._tracker = CostTracker(settings=self.settings)
            self._llm = LLMClient(self.settings, self._tracker)
        return self._llm

    def reset_cost_tracker(self) -> CostTracker:
        self._tracker = CostTracker(settings=self.settings)
        self._llm = LLMClient(self.settings, self._tracker)
        return self._tracker

    def ensure_seeded(self) -> None:
        if not self.seeded and self.settings.auto_seed_knowledge:
            if self.settings.vector_store_backend == "qdrant":
                wait_for_qdrant(self.settings)
            seed_knowledge_base(self.vector_store, self.settings)
            self.seeded = True


_container: AppContainer | None = None


def get_container() -> AppContainer:
    global _container
    if _container is None:
        settings = get_settings()
        embedder = build_embedder(settings)
        _container = AppContainer(
            settings=settings,
            vector_store=build_vector_store(settings, embedder),
            reranker=build_reranker(settings),
            repository=FindingRepository(settings),
        )
        _container.ensure_seeded()
    return _container


def reset_container() -> None:
    """Reset container — for tests."""
    global _container
    _container = None
