"""Vector store abstraction — in-memory and Qdrant backends."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Any, Protocol

import numpy as np

from src.core.config import Settings
from src.core.exceptions import RetrievalError
from src.core.logging import get_logger
from src.retrieval.embedder import Embedder, build_embedder
from src.retrieval.qdrant_utils import ensure_collection, get_qdrant_client, recreate_collection

logger = get_logger(__name__)


@dataclass
class Document:
    id: str
    collection: str
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class SearchResult:
    id: str
    collection: str
    text: str
    score: float
    metadata: dict[str, Any] = field(default_factory=dict)


class VectorStore(Protocol):
    def upsert(self, collection: str, documents: list[Document]) -> None:
        ...

    def search(
        self,
        collection: str,
        query: str,
        *,
        limit: int = 20,
        tenant_id: str | None = None,
    ) -> list[SearchResult]:
        ...


class MemoryVectorStore:
    """In-memory vector store for local dev and tests."""

    def __init__(self, embedder: Embedder) -> None:
        self._embedder = embedder
        self._docs: dict[str, list[tuple[Document, list[float]]]] = {}

    def upsert(self, collection: str, documents: list[Document]) -> None:
        bucket = self._docs.setdefault(collection, [])
        texts = [d.text for d in documents]
        vectors = self._embedder.embed(texts)
        existing_ids = {d.id for d, _ in bucket}
        for doc, vec in zip(documents, vectors, strict=True):
            if doc.id in existing_ids:
                bucket = [(d, v) for d, v in bucket if d.id != doc.id]
                self._docs[collection] = bucket
                existing_ids.discard(doc.id)
            bucket.append((doc, vec))

    def search(
        self,
        collection: str,
        query: str,
        *,
        limit: int = 20,
        tenant_id: str | None = None,
    ) -> list[SearchResult]:
        bucket = self._docs.get(collection, [])
        if not bucket:
            return []
        qvec = np.array(self._embedder.embed([query])[0])
        scored: list[SearchResult] = []
        for doc, vec in bucket:
            if tenant_id and doc.metadata.get("tenant_id") not in (None, tenant_id):
                continue
            v = np.array(vec)
            score = float(np.dot(qvec, v) / (np.linalg.norm(qvec) * np.linalg.norm(v) + 1e-9))
            scored.append(
                SearchResult(
                    id=doc.id,
                    collection=collection,
                    text=doc.text,
                    score=score,
                    metadata=doc.metadata,
                )
            )
        scored.sort(key=lambda r: r.score, reverse=True)
        return scored[:limit]


class QdrantVectorStore:
    """Qdrant-backed vector store with batched upserts."""

    def __init__(self, settings: Settings, embedder: Embedder) -> None:
        from qdrant_client.models import PointStruct

        self._settings = settings
        self._embedder = embedder
        self._client = get_qdrant_client(settings)
        self._PointStruct = PointStruct
        self._dim: int | None = None

    def _point_id(self, doc_id: str) -> str:
        return str(uuid.uuid5(uuid.NAMESPACE_DNS, doc_id))

    def _embedding_dim(self, sample_text: str = "dimension probe") -> int:
        if self._dim is not None:
            return self._dim
        dim = getattr(self._embedder, "dimension", None)
        if dim is None:
            lazy = getattr(self._embedder, "_inner", None)
            if lazy is not None:
                dim = getattr(lazy, "dimension", None)
        if dim is None:
            dim = len(self._embedder.embed([sample_text])[0])
        self._dim = dim
        return dim

    def _prepare_collection(self, collection: str, *, recreate: bool = False) -> int:
        dim = self._embedding_dim()
        if recreate:
            recreate_collection(self._client, collection, dim)
        else:
            ensure_collection(self._client, collection, dim)
        return dim

    def upsert(self, collection: str, documents: list[Document]) -> None:
        if not documents:
            return
        self._prepare_collection(
            collection,
            recreate=self._settings.qdrant_recreate_collections,
        )
        batch_size = self._settings.qdrant_upsert_batch_size
        for i in range(0, len(documents), batch_size):
            batch = documents[i : i + batch_size]
            vectors = self._embedder.embed([d.text for d in batch])
            points = [
                self._PointStruct(
                    id=self._point_id(d.id),
                    vector=vec,
                    payload={"text": d.text, "source_id": d.id, **d.metadata},
                )
                for d, vec in zip(batch, vectors, strict=True)
            ]
            self._client.upsert(collection_name=collection, points=points)
        logger.info("qdrant_upserted", collection=collection, count=len(documents))

    def search(
        self,
        collection: str,
        query: str,
        *,
        limit: int = 20,
        tenant_id: str | None = None,
    ) -> list[SearchResult]:
        if not self._client.collection_exists(collection):
            return []
        qvec = self._embedder.embed([query])[0]
        query_filter = None
        if tenant_id:
            from qdrant_client.models import FieldCondition, Filter, MatchValue

            query_filter = Filter(
                must=[FieldCondition(key="tenant_id", match=MatchValue(value=tenant_id))]
            )
        try:
            hits = self._qdrant_search(
                collection=collection,
                query_vector=qvec,
                limit=limit,
                query_filter=query_filter,
            )
        except Exception as exc:
            raise RetrievalError(f"Qdrant search failed on {collection}: {exc}") from exc
        return [
            SearchResult(
                id=str(h.payload.get("source_id", h.id)),
                collection=collection,
                text=str(h.payload.get("text", "")),
                score=float(h.score or 0.0),
                metadata={k: v for k, v in (h.payload or {}).items() if k != "text"},
            )
            for h in hits
        ]

    def _qdrant_search(
        self,
        *,
        collection: str,
        query_vector: list[float],
        limit: int,
        query_filter: Any,
    ) -> list[Any]:
        """Vector search — query_points (client >=1.12) with search() fallback."""
        if hasattr(self._client, "query_points"):
            response = self._client.query_points(
                collection_name=collection,
                query=query_vector,
                limit=limit,
                query_filter=query_filter,
            )
            return list(response.points)
        return self._client.search(
            collection_name=collection,
            query_vector=query_vector,
            limit=limit,
            query_filter=query_filter,
        )


def build_vector_store(settings: Settings, embedder: Embedder | None = None) -> VectorStore:
    emb = embedder or build_embedder(settings)
    if settings.vector_store_backend == "qdrant":
        return QdrantVectorStore(settings, emb)
    return MemoryVectorStore(emb)
