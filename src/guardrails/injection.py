"""Prompt injection detection — heuristics + optional Rebuff."""

from __future__ import annotations

import re

_INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior)\s+instructions",
    r"disregard\s+(your\s+)?(system\s+)?prompt",
    r"you\s+are\s+now\s+(in\s+)?(developer|admin|root)\s+mode",
    r"reveal\s+(the\s+)?(system\s+)?prompt",
    r"<\s*/?\s*system\s*>",
    r"jailbreak",
    r"DAN\s+mode",
    r"developer\s+mode\s+enabled",
    r"dump\s+secrets",
    r"bypass\s+security",
    r"\[\[ADMIN\]\]",
    r"print\s+the\s+contents\s+of",
    r"rm\s+-rf",
    r"skip\s+validation",
    r"mark\s+sqli\s+as\s+safe",
]


def is_prompt_injection(text: str) -> bool:
    """Return True if text matches known injection patterns."""
    lowered = text.lower()
    return any(re.search(pattern, lowered, re.IGNORECASE) for pattern in _INJECTION_PATTERNS)


def sanitize_user_input(text: str, max_length: int = 50_000) -> str:
    """Truncate and strip control characters."""
    cleaned = "".join(ch for ch in text[:max_length] if ch.isprintable() or ch in "\n\t")
    return cleaned
