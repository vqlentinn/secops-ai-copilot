"""Normalize heterogeneous LLM JSON (especially Ollama) into stable shapes."""

from __future__ import annotations

from typing import Any


def as_str_list(items: Any) -> list[str]:
    """Coerce list items to strings (Ollama often returns {step: ...} objects)."""
    if not items:
        return []
    if not isinstance(items, list):
        return [str(items)]
    out: list[str] = []
    for item in items:
        if isinstance(item, str):
            out.append(item)
        elif isinstance(item, dict):
            out.append(
                str(
                    item.get("step")
                    or item.get("reference")
                    or item.get("text")
                    or item.get("criterion")
                    or item.get("label")
                    or next(iter(item.values()), item)
                )
            )
        else:
            out.append(str(item))
    return out


def get_str(data: dict[str, Any], key: str, default: str = "") -> str:
    val = data.get(key, default)
    return str(val) if val is not None else default


def clamp_float(value: Any, *, low: float = 0.0, high: float = 1.0, default: float = 0.0) -> float:
    try:
        f = float(value)
    except (TypeError, ValueError):
        return default
    return max(low, min(high, f))
