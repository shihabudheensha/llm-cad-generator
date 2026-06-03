import pytest
from llm_client import strip_thinking, extract_json


# ── strip_thinking ────────────────────────────────────────────────────────────

def test_strip_thinking_removes_think_block() -> None:
    raw = "<think>some reasoning here</think>\n{\"tool\": \"create_box\"}"
    result = strip_thinking(raw)
    assert result == '{"tool": "create_box"}'


def test_strip_thinking_no_think_block() -> None:
    raw = '{"tool": "create_box"}'
    result = strip_thinking(raw)
    assert result == '{"tool": "create_box"}'


def test_strip_thinking_multiline_think_block() -> None:
    raw = "<think>\nline one\nline two\n</think>\n{\"tool\": \"create_cylinder\"}"
    result = strip_thinking(raw)
    assert result == '{"tool": "create_cylinder"}'


# ── extract_json ──────────────────────────────────────────────────────────────

def test_extract_json_clean_response() -> None:
    raw = '{"tool": "create_box", "params": {"length": 50, "width": 30, "height": 10}}'
    result = extract_json(raw)
    assert result["tool"] == "create_box"
    assert result["params"]["length"] == 50


def test_extract_json_with_surrounding_text() -> None:
    raw = 'Sure! Here is the JSON:\n{"tool": "create_cylinder", "params": {"radius": 25, "height": 50}}\nHope that helps!'
    result = extract_json(raw)
    assert result["tool"] == "create_cylinder"


def test_extract_json_with_think_block() -> None:
    raw = "<think>reasoning</think>\n{\"tool\": \"create_hollow_cylinder\", \"params\": {}}"
    result = extract_json(raw)
    assert result["tool"] == "create_hollow_cylinder"


def test_extract_json_unknown_tool() -> None:
    raw = '{"tool": "unknown", "params": {}}'
    result = extract_json(raw)
    assert result["tool"] == "unknown"
    assert result["params"] == {}


def test_extract_json_no_json_raises_error() -> None:
    with pytest.raises(ValueError):
        extract_json("there is no json here at all")


def test_extract_json_invalid_json_raises_error() -> None:
    with pytest.raises(ValueError):
        extract_json("{tool: create_box, params: {}}")

def test_extract_json_empty_string_raises_error() -> None:
    with pytest.raises(ValueError):
        extract_json("")


def test_extract_json_whitespace_only_raises_error() -> None:
    with pytest.raises(ValueError):
        extract_json("   ")