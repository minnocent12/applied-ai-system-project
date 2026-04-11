"""
Agentic investigation loop — powered by Google Gemini (free tier).

Four sequential steps:
  1. Analyze  — understand what the code is supposed to do
  2. Identify — find all bugs with line numbers and explanations
  3. Fix       — produce corrected code with a change log
  4. Verify    — self-critique the fix before returning results
"""

import os

from google import genai
from google.genai import types

from guardrails import log_api_call, log_error

MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

# ---------------------------------------------------------------------------
# System prompts — one per agent step
# ---------------------------------------------------------------------------

SYSTEM_ANALYZE = """You are an expert Python code analyst.
Your task is to understand what a given Python snippet is supposed to do.

Read the code carefully and explain:
1. The intended purpose and overall functionality
2. What inputs it expects and what outputs it should produce
3. The key logic or algorithm used

Be concise (2-4 sentences). Do NOT identify bugs yet — just understand intent."""

SYSTEM_IDENTIFY = """You are an expert Python debugger.
Given a code snippet and its intended purpose, identify every bug present.

For each bug, output:
- **Bug #N** — short title
  - Line: approximate line number(s)
  - Type: logic error | syntax error | runtime error | semantic error
  - Problem: clear description of what is wrong
  - Severity: high | medium | low

If you find no bugs, say exactly: "No bugs found."
Format your response as a numbered list."""

SYSTEM_FIX = """You are an expert Python developer.
Given buggy code and a list of identified bugs, produce the corrected version.

Your response must contain exactly two sections:
1. **Fixed Code** — the complete corrected snippet inside a ```python code block
2. **Changes Made** — a numbered list matching each bug, explaining what was changed and why

Preserve the original code's style and structure. Do not add unrelated improvements."""

SYSTEM_VERIFY = """You are a senior code reviewer performing a final quality check.

You are given:
- The original buggy code
- The bugs that were identified
- The proposed fix

Evaluate whether the fix correctly and completely resolves every identified bug.

Start your response with EXACTLY one of these verdicts on its own line:
  VERIFIED  — if the fix correctly addresses all bugs
  PARTIAL   — if the fix addresses some but not all bugs
  INCORRECT — if the fix is wrong or introduces new issues

Then write 2-4 sentences explaining your verdict."""


# ---------------------------------------------------------------------------
# Module-level client (set once by get_client())
# ---------------------------------------------------------------------------
_client: genai.Client | None = None


# ---------------------------------------------------------------------------
# Internal helper
# ---------------------------------------------------------------------------

def _call_gemini(system: str, user: str) -> str:
    """Send a single-turn message to Gemini/Gemma and return the response text."""
    if MODEL.startswith("gemma"):
        # Gemma models don't support system_instruction — prepend it to the user message
        response = _client.models.generate_content(
            model=MODEL,
            contents=f"{system}\n\n{user}",
        )
    else:
        response = _client.models.generate_content(
            model=MODEL,
            contents=user,
            config=types.GenerateContentConfig(system_instruction=system),
        )

    usage = getattr(response, "usage_metadata", None)
    log_api_call(
        model=MODEL,
        input_tokens=getattr(usage, "prompt_token_count", None) or 0,
        output_tokens=getattr(usage, "candidates_token_count", None) or 0,
    )

    return response.text


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def get_client() -> None:
    """Initialise the Gemini client with the API key from the environment."""
    global _client
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is not set. "
            "Copy .env.example to .env and add your free key."
        )
    _client = genai.Client(api_key=api_key)


def analyze_code(code: str) -> str:
    """Step 1: Understand the code's intent."""
    return _call_gemini(
        SYSTEM_ANALYZE,
        f"Analyze this Python code:\n\n```python\n{code}\n```",
    )


def identify_bugs(code: str, analysis: str) -> str:
    """Step 2: Identify all bugs, informed by the prior analysis."""
    user_msg = (
        f"Python code:\n```python\n{code}\n```\n\n"
        f"Code analysis:\n{analysis}\n\n"
        "Now identify all bugs in the code."
    )
    return _call_gemini(SYSTEM_IDENTIFY, user_msg)


def propose_fix(code: str, bugs: str) -> str:
    """Step 3: Produce corrected code addressing the identified bugs."""
    user_msg = (
        f"Original code:\n```python\n{code}\n```\n\n"
        f"Bugs identified:\n{bugs}\n\n"
        "Provide the corrected code."
    )
    return _call_gemini(SYSTEM_FIX, user_msg)


def verify_fix(code: str, bugs: str, fix: str) -> str:
    """Step 4: Self-verify whether the proposed fix resolves all bugs."""
    user_msg = (
        f"Original code:\n```python\n{code}\n```\n\n"
        f"Bugs identified:\n{bugs}\n\n"
        f"Proposed fix:\n{fix}\n\n"
        "Is this fix correct and complete?"
    )
    return _call_gemini(SYSTEM_VERIFY, user_msg)


# ---------------------------------------------------------------------------
# Convenience wrapper
# ---------------------------------------------------------------------------

def investigate_glitch(code: str) -> dict:
    """
    Run the full 4-step agentic investigation and return all step results.

    Returns:
        {"analysis": str, "bugs": str, "fix": str, "verification": str}
    """
    get_client()
    try:
        analysis = analyze_code(code)
        bugs = identify_bugs(code, analysis)
        fix = propose_fix(code, bugs)
        verification = verify_fix(code, bugs, fix)
    except Exception as exc:
        log_error(exc, context="investigate_glitch")
        raise

    return {
        "analysis": analysis,
        "bugs": bugs,
        "fix": fix,
        "verification": verification,
    }
