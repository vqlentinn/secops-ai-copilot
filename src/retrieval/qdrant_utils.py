"""Qdrant helpers — health check, collection management."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING

import httpx

from src.core.config import Settings
from src.core.exceptions import RetrievalError
from src.core.logging import get_logger

if TYPE_CHECKING:
    from qdrant_client import QdrantClient

logger = get_logger(__name__)


def wait_for_qdrant(settings: Settings, *, timeout_sec: int | None = None) -> None:
    """Block until Qdrant /readyz responds."""
    timeout = timeout_sec or settings.qdrant_wait_timeout_sec
    url = f"{settings.qdrant_url.rstrip('/')}/readyz"
    deadline = time.monotonic() + timeout
    last_error: str | None = None
    while time.monotonic() < deadline:
        try:
            resp = httpx.get(url, timeout=2.0)
            if resp.status_code == 200:
                logger.info("qdrant_ready", url=settings.qdrant_url)
                return
            last_error = f"status {resp.status_code}"
        except Exception as exc:
            last_error = str(exc)
        time.sleep(1.0)
    raise RetrievalError(f"Qdrant not ready after {timeout}s: {last_error}")


def get_qdrant_client(settings: Settings) -> QdrantClient:
    from qdrant_client import QdrantClient

    api_key = settings.qdrant_api_key.get_secret_value() if settings.qdrant_api_key else None
    return QdrantClient(
        url=settings.qdrant_url,
        api_key=api_key,
        timeout=30,
        check_compatibility=False,
    )


def recreate_collection(client: QdrantClient, name: str, dim: int) -> None:
    """Drop and recreate a collection with the given vector size."""
    from qdrant_client.models import Distance, VectorParams

    if client.collection_exists(name):
        client.delete_collection(name)
        logger.info("qdrant_collection_deleted", collection=name)
    client.create_collection(
        collection_name=name,
        vectors_config=VectorParams(size=dim, distance=Distance.COSINE),
    )
    logger.info("qdrant_collection_created", collection=name, dim=dim)


def ensure_collection(client: QdrantClient, name: str, dim: int) -> None:
    """Create collection if missing; raise if dimension mismatch."""
    from qdrant_client.models import Distance, VectorParams

    if not client.collection_exists(name):
        client.create_collection(
            collection_name=name,
            vectors_config=VectorParams(size=dim, distance=Distance.COSINE),
        )
        return
    info = client.get_collection(name)
    existing_dim = info.config.params.vectors.size  # type: ignore[union-attr]
    if existing_dim != dim:
        raise RetrievalError(
            f"Collection {name} dim={existing_dim} != embedder dim={dim}. "
            "Set QDRANT_RECREATE_COLLECTIONS=true to rebuild."
        )


def is_qdrant_healthy(settings: Settings) -> bool:
    try:
        wait_for_qdrant(settings, timeout_sec=2)
        return True
    except Exception:
        return False
