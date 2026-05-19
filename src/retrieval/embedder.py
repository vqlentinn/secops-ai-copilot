"""Text embeddings — mock (hash) or sentence-transformers (bge-m3)."""

from __future__ import annotations

import hashlib
import struct
from typing import Protocol

import numpy as np

from src.core.config import Settings
from src.core.logging import get_logger

logger = get_logger(__name__)

# bge-m3 dense embedding size
BGE_M3_DIM = 1024


class Embedder(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]:
        ...


class MockEmbedder:
    """Deterministic pseudo-embeddings for dev/tests without GPU."""

    def __init__(self, dim: int = 384) -> None:
        self.dim = dim
        self.dimension = dim

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [_hash_embed(t, self.dim) for t in texts]


class SentenceTransformerEmbedder:
    """Production embedder using BAAI/bge-m3."""

    def __init__(self, settings: Settings) -> None:
        import os

        from sentence_transformers import SentenceTransformer

        os.environ.setdefault("HF_HOME", settings.hf_home)
        self._settings = settings
        self._model = SentenceTransformer(
            settings.embedding_model,
            device=settings.embedding_device,
            trust_remote_code=True,
        )
        probe = self._model.encode(["probe"], normalize_embeddings=True)
        self.dimension = int(probe.shape[1])
        logger.info("embedder_ready", model=settings.embedding_model, dim=self.dimension)

    def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        batch_size = self._settings.embedding_batch_size
        all_vectors: list[list[float]] = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]
            vectors = self._model.encode(
                batch,
                normalize_embeddings=True,
                show_progress_bar=False,
                batch_size=min(batch_size, len(batch)),
            )
            all_vectors.extend(v.tolist() for v in vectors)
        return all_vectors


def _hash_embed(text: str, dim: int) -> list[float]:
    digest = hashlib.sha256(text.encode()).digest()
    floats: list[float] = []
    while len(floats) < dim:
        for i in range(0, len(digest) - 3, 4):
            floats.append(struct.unpack("!f", digest[i : i + 4])[0])
            if len(floats) >= dim:
                break
        digest = hashlib.sha256(digest).digest()
    arr = np.array(floats[:dim], dtype=np.float32)
    arr /= np.linalg.norm(arr) + 1e-9
    return arr.tolist()


def build_embedder(settings: Settings, *, lazy: bool = True) -> Embedder:
    if settings.embedding_mock_mode:
        return MockEmbedder()
    if lazy:
        from src.retrieval.lazy_models import LazyEmbedder

        return LazyEmbedder(settings)
    return SentenceTransformerEmbedder(settings)
