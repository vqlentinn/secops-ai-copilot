"""Simple parent-child text chunking."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Chunk:
    text: str
    parent_id: str
    chunk_id: str
    token_estimate: int


def estimate_tokens(text: str) -> int:
    return max(1, len(text.split()))


def chunk_text(
    text: str,
    *,
    parent_id: str,
    child_tokens: int = 500,
    parent_tokens: int = 2000,
) -> list[Chunk]:
    """Split text into child chunks; parent window used for metadata grouping."""
    words = text.split()
    if not words:
        return []
    parent_window = max(child_tokens, parent_tokens)
    chunks: list[Chunk] = []
    step = child_tokens
    for i in range(0, len(words), step):
        window = words[i : i + parent_window]
        child_words = window[:child_tokens]
        chunk_text_str = " ".join(child_words)
        idx = len(chunks)
        chunks.append(
            Chunk(
                text=chunk_text_str,
                parent_id=parent_id,
                chunk_id=f"{parent_id}-chunk-{idx}",
                token_estimate=estimate_tokens(chunk_text_str),
            )
        )
    return chunks
