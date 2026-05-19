"""PII detection and redaction — Presidio (optional) with regex fallback."""

from __future__ import annotations

import re

from src.core.config import get_settings

_EMAIL = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
_PHONE = re.compile(r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b")
_SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
_API_KEY = re.compile(r"\b(sk-[a-zA-Z0-9]{20,}|AKIA[0-9A-Z]{16})\b")


def redact_pii(text: str) -> str:
    """Redact common PII patterns from text."""
    settings = get_settings()
    if settings.presidio_enabled and settings.presidio_use_nlp:
        try:
            from presidio_analyzer import AnalyzerEngine
            from presidio_anonymizer import AnonymizerEngine
            from presidio_anonymizer.entities import OperatorConfig

            analyzer = AnalyzerEngine()
            anonymizer = AnonymizerEngine()
            results = analyzer.analyze(text=text, language="en")
            return anonymizer.anonymize(
                text=text,
                analyzer_results=results,
                operators={"DEFAULT": OperatorConfig("replace", {"new_value": "<REDACTED>"})},
            ).text
        except Exception:
            pass
    return _regex_redact(text)


def _regex_redact(text: str) -> str:
    text = _EMAIL.sub("<EMAIL_REDACTED>", text)
    text = _PHONE.sub("<PHONE_REDACTED>", text)
    text = _SSN.sub("<SSN_REDACTED>", text)
    return _API_KEY.sub("<SECRET_REDACTED>", text)


def contains_pii(text: str) -> bool:
    """Heuristic PII check for blocking."""
    return bool(_EMAIL.search(text) or _SSN.search(text) or _API_KEY.search(text))
