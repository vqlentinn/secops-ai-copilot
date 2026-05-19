"""Tests for LLM response normalization."""

from src.llm.normalize import as_str_list, clamp_float


def test_as_str_list_plain_strings() -> None:
    assert as_str_list(["a", "b"]) == ["a", "b"]


def test_as_str_list_dict_steps() -> None:
    raw = [{"step": "Use parameterized queries"}, {"step": "Add tests"}]
    assert as_str_list(raw) == ["Use parameterized queries", "Add tests"]


def test_clamp_float() -> None:
    assert clamp_float(1.5, low=0.0, high=1.0, default=0.0) == 1.0
    assert clamp_float("bad", default=0.2) == 0.2
