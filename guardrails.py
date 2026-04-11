"""Input validation, output safety, and logging for the AI Code Glitch Investigator."""

import logging
import os

# ---------------------------------------------------------------------------
# Logging setup — writes to app.log in the project directory
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("app.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Input validation constants
# ---------------------------------------------------------------------------
MAX_LINES = 200
MIN_CHARS = 10


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def validate_input(code: str) -> tuple:
    """
    Validate user-submitted code before sending to the agent.

    Returns:
        (is_valid: bool, error_message: str)
    """
    if not code or not code.strip():
        return False, "Please paste some Python code to investigate."

    if len(code.strip()) < MIN_CHARS:
        return False, "Code snippet is too short to analyze. Please provide more context."

    lines = code.strip().splitlines()
    if len(lines) > MAX_LINES:
        return False, f"Code exceeds {MAX_LINES} lines. Please submit a shorter snippet."

    return True, ""


# ---------------------------------------------------------------------------
# Logging helpers
# ---------------------------------------------------------------------------

def log_api_call(model: str, input_tokens: int, output_tokens: int) -> None:
    """Log an API call with token usage."""
    logger.info(
        "API call | model=%s | input_tokens=%d | output_tokens=%d | total_tokens=%d",
        model,
        input_tokens,
        output_tokens,
        input_tokens + output_tokens,
    )


def log_investigation(code_lines: int, step: str, status: str) -> None:
    """Log a step in the investigation workflow."""
    logger.info(
        "Investigation | step=%s | status=%s | code_lines=%d",
        step,
        status,
        code_lines,
    )


def log_error(error: Exception, context: str = "") -> None:
    """Log an error with context."""
    logger.error(
        "Error | context=%s | type=%s | message=%s",
        context,
        type(error).__name__,
        str(error),
    )
