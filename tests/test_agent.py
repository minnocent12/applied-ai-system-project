"""
Tests for guardrails, logic_utils, and the agentic investigation loop.

Gemini API calls in agent.py are mocked so these tests run without a real key.
"""

from unittest.mock import patch

import pytest

from guardrails import validate_input
from logic_utils import count_bugs_mentioned, extract_code_block, parse_verification_verdict

# ---------------------------------------------------------------------------
# guardrails — validate_input
# ---------------------------------------------------------------------------

def test_validate_empty_string():
    valid, msg = validate_input("")
    assert not valid
    assert msg


def test_validate_whitespace_only():
    valid, msg = validate_input("   \n  ")
    assert not valid


def test_validate_too_short():
    valid, msg = validate_input("x=1")
    assert not valid


def test_validate_valid_code():
    code = "def add(a, b):\n    return a - b  # bug here"
    valid, msg = validate_input(code)
    assert valid
    assert msg == ""


def test_validate_too_many_lines():
    code = "\n".join(["x = 1"] * 201)
    valid, msg = validate_input(code)
    assert not valid
    assert "200" in msg


def test_validate_exactly_max_lines():
    code = "\n".join(["x = 1"] * 200)
    valid, msg = validate_input(code)
    assert valid


# ---------------------------------------------------------------------------
# logic_utils — extract_code_block
# ---------------------------------------------------------------------------

def test_extract_fenced_python_block():
    text = "Here is the fix:\n```python\ndef add(a, b):\n    return a + b\n```\nDone."
    result = extract_code_block(text)
    assert "def add" in result
    assert "```" not in result


def test_extract_fenced_block_no_language():
    text = "Fix:\n```\nreturn x + 1\n```"
    result = extract_code_block(text)
    assert "return x + 1" in result
    assert "```" not in result


def test_extract_no_block_returns_stripped_text():
    result = extract_code_block("  just plain text  ")
    assert result == "just plain text"


# ---------------------------------------------------------------------------
# logic_utils — count_bugs_mentioned
# ---------------------------------------------------------------------------

def test_count_bugs_empty():
    assert count_bugs_mentioned("") == 0


def test_count_no_bugs_found():
    assert count_bugs_mentioned("No bugs found.") == 0


def test_count_three_bugs():
    bugs = "1. Off-by-one error\n2. Wrong operator used\n3. Missing return statement"
    assert count_bugs_mentioned(bugs) == 3


def test_count_single_bug():
    assert count_bugs_mentioned("1. Variable used before assignment") == 1


def test_count_bug_hash_format():
    bugs = "Bug #1 — Wrong operator\nBug #2 — Off-by-one\nBug #3 — Empty list\nBug #4 — Index error"
    assert count_bugs_mentioned(bugs) == 4


# ---------------------------------------------------------------------------
# logic_utils — parse_verification_verdict
# ---------------------------------------------------------------------------

def test_verdict_verified():
    assert parse_verification_verdict("VERIFIED\nThe fix looks correct.") == "VERIFIED"


def test_verdict_partial():
    assert parse_verification_verdict("PARTIAL\nOnly bug #1 was fixed.") == "PARTIAL"


def test_verdict_incorrect():
    assert parse_verification_verdict("INCORRECT\nThis introduces a new bug.") == "INCORRECT"


def test_verdict_unknown_text():
    assert parse_verification_verdict("The fix seems okay.") == "UNKNOWN"


def test_verdict_case_insensitive():
    assert parse_verification_verdict("verified: all bugs addressed") == "VERIFIED"


# ---------------------------------------------------------------------------
# agent — investigate_glitch (mocked — no API key needed)
# ---------------------------------------------------------------------------

def test_investigate_glitch_returns_all_keys():
    from agent import investigate_glitch

    with patch("agent.get_client"), \
         patch("agent._call_gemini", return_value="Mock response"):
        result = investigate_glitch("def foo():\n    return 1 - 1")

    assert set(result.keys()) == {"analysis", "bugs", "fix", "verification"}


def test_investigate_glitch_values_are_strings():
    from agent import investigate_glitch

    with patch("agent.get_client"), \
         patch("agent._call_gemini", return_value="Some text"):
        result = investigate_glitch("x = 1 + 1")

    for key, value in result.items():
        assert isinstance(value, str), f"Expected str for '{key}', got {type(value)}"


def test_investigate_glitch_calls_four_steps():
    """The agent must make exactly 4 Gemini API calls (one per step)."""
    from agent import investigate_glitch

    with patch("agent.get_client"), \
         patch("agent._call_gemini", return_value="response") as mock_call:
        investigate_glitch("def broken(): pass")

    assert mock_call.call_count == 4


def test_investigate_glitch_propagates_api_error():
    from agent import investigate_glitch

    with patch("agent.get_client"), \
         patch("agent._call_gemini", side_effect=RuntimeError("API error")):
        with pytest.raises(RuntimeError, match="API error"):
            investigate_glitch("def foo(): pass")
