"""Unit tests for scanner parsers."""

from __future__ import annotations

from typing import Any

import pytest
from src.core.exceptions import ParserError
from src.parsers.semgrep import parse_semgrep_json


def test_parse_semgrep_json(sample_semgrep_payload: dict[str, Any]) -> None:
    findings = parse_semgrep_json(sample_semgrep_payload)
    assert len(findings) == 3
    assert all(f.tool == "semgrep" for f in findings)
    sqli = next(f for f in findings if "sqli" in f.rule_id)
    assert sqli.severity == "high"
    assert sqli.line == 42
    assert "CWE-89" in sqli.cwe[0]
    assert "/" not in sqli.id
    assert "app_db_queries.py" in sqli.id


def test_parse_semgrep_invalid_payload() -> None:
    with pytest.raises(ParserError, match="results"):
        parse_semgrep_json({})
