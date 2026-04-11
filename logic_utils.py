"""
Helper utilities for parsing and interpreting agent responses.

These functions are used by app.py to extract structured information
from the free-text responses returned by the Gemini agent steps.
"""

import re


def extract_code_block(text: str) -> str:
    """
    Extract the first Python code block from a markdown-formatted string.

    Returns the raw code without the ``` fences, or the original text
    stripped if no fenced block is found.
    """
    pattern = r"```(?:python)?\n(.*?)```"
    match = re.search(pattern, text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return text.strip()


def count_bugs_mentioned(bugs_text: str) -> int:
    """
    Count the number of bugs listed in the agent's bug-identification response.

    Looks for numbered list items (e.g. "1.", "2.") as produced by the
    SYSTEM_IDENTIFY prompt in agent.py.

    Returns 0 for empty/no-bug responses, otherwise the count found.
    """
    if not bugs_text or not bugs_text.strip():
        return 0
    if "no bugs found" in bugs_text.lower():
        return 0
    # Match numbered list items ("1.", "2.") OR "Bug #N" style headings
    numbered = re.findall(r"^\s*\d+\.", bugs_text, re.MULTILINE)
    bug_hash = re.findall(r"bug\s*#\s*\d+", bugs_text, re.IGNORECASE)
    return len(numbered) or len(bug_hash)


def parse_verification_verdict(verification_text: str) -> str:
    """
    Extract the verdict keyword from the agent's verification response.

    The SYSTEM_VERIFY prompt asks the agent to start with VERIFIED, PARTIAL,
    or INCORRECT on its own line. This function returns whichever keyword
    appears first (case-insensitive).

    Returns one of: "VERIFIED" | "PARTIAL" | "INCORRECT" | "UNKNOWN"
    """
    text_upper = verification_text.upper()
    # Check PARTIAL before VERIFIED because "PARTIAL" doesn't contain "VERIFIED"
    # but we want to avoid false positives if both words appear.
    if "PARTIAL" in text_upper:
        return "PARTIAL"
    if "VERIFIED" in text_upper:
        return "VERIFIED"
    if "INCORRECT" in text_upper:
        return "INCORRECT"
    return "UNKNOWN"
