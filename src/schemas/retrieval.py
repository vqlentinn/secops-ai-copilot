"""RAG retrieval chunk model."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class RetrievedChunk(BaseModel):
    """Chunk retrieved from vector store before reranking."""

    source_id: str
    collection: str
    text: str
    score: float
    point_id: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
