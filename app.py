import os

from dotenv import load_dotenv

load_dotenv()

import streamlit as st
from agent import get_client, analyze_code, identify_bugs, propose_fix, verify_fix
from guardrails import validate_input, log_investigation, log_error
from logic_utils import count_bugs_mentioned, parse_verification_verdict, extract_code_block

st.set_page_config(page_title="AI Code Glitch Investigator", page_icon="🔍")
st.title("🔍 AI Code Glitch Investigator")
st.caption("Paste buggy Python code — an AI agent will investigate it step by step.")

# ---------------------------------------------------------------------------
# Guard: require API key before anything else
# ---------------------------------------------------------------------------
if not os.environ.get("GEMINI_API_KEY"):
    st.error(
        "**GEMINI_API_KEY is not set.**  \n"
        "Copy `.env.example` to `.env`, add your free key from "
        "https://aistudio.google.com/app/apikey, then restart with `streamlit run app.py`."
    )
    st.stop()

# ---------------------------------------------------------------------------
# Session state initialisation
# ---------------------------------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = []
if "current_result" not in st.session_state:
    st.session_state.current_result = None
if "input_key" not in st.session_state:
    st.session_state.input_key = 0

# ---------------------------------------------------------------------------
# Code input
# ---------------------------------------------------------------------------
st.subheader("Paste Code to Investigate")
code_input = st.text_area(
    "Python code:",
    height=220,
    key=f"code_input_{st.session_state.input_key}",
    placeholder=(
        "def calculate_average(numbers):\n"
        "    total = 0\n"
        "    for n in numbers:\n"
        "        total = total - n   # bug: should use +\n"
        "    return total / len(numbers)\n"
    ),
)

# Three buttons directly below the input box
col1, col2, col3 = st.columns(3)
with col1:
    investigate = st.button("🔍 Investigate", type="primary", use_container_width=True)
with col2:
    if st.button("🗑️ Clear Input", use_container_width=True):
        st.session_state.input_key += 1
        st.rerun()
with col3:
    if st.button("🧹 Clear Results", use_container_width=True):
        st.session_state.history = []
        st.session_state.current_result = None
        st.rerun()

# ---------------------------------------------------------------------------
# Run the agentic investigation
# ---------------------------------------------------------------------------
if investigate:
    valid, error_msg = validate_input(code_input)
    if not valid:
        st.error(error_msg)
    else:
        with st.status("Agent investigating your code...", expanded=True) as status:
            try:
                get_client()
                lines = len(code_input.splitlines())

                log_investigation(lines, "analyze", "started")
                st.write("🔬 **Step 1:** Analyzing code intent...")
                analysis = analyze_code(code_input)
                log_investigation(lines, "analyze", "done")

                log_investigation(lines, "identify", "started")
                st.write("🐛 **Step 2:** Identifying bugs...")
                bugs = identify_bugs(code_input, analysis)
                log_investigation(lines, "identify", "done")

                log_investigation(lines, "fix", "started")
                st.write("🔧 **Step 3:** Proposing fixes...")
                fix = propose_fix(code_input, bugs)
                log_investigation(lines, "fix", "done")

                log_investigation(lines, "verify", "started")
                st.write("✅ **Step 4:** Verifying solution...")
                verification = verify_fix(code_input, bugs, fix)
                log_investigation(lines, "verify", "done")

                status.update(
                    label="✅ Investigation complete!", state="complete", expanded=False
                )

                verdict = parse_verification_verdict(verification)
                bug_count = count_bugs_mentioned(bugs)

                entry = {
                    "code": code_input,
                    "result": {
                        "analysis": analysis,
                        "bugs": bugs,
                        "fix": fix,
                        "verification": verification,
                    },
                    "verdict": verdict,
                    "bug_count": bug_count,
                }
                st.session_state.current_result = entry
                st.session_state.history.insert(0, entry)

            except Exception as e:
                log_error(e, "investigation")
                status.update(label="❌ Investigation failed", state="error")
                st.error(f"Something went wrong: {e}")

        st.rerun()

# ---------------------------------------------------------------------------
# Display current investigation results
# ---------------------------------------------------------------------------
if st.session_state.current_result:
    r = st.session_state.current_result
    res = r["result"]
    verdict = r["verdict"]
    bug_count = r["bug_count"]

    st.divider()
    st.subheader("Investigation Report")

    with st.expander("📄 Code Submitted", expanded=True):
        st.code(r["code"], language="python")

    verdict_icons = {
        "VERIFIED": "✅",
        "PARTIAL": "⚠️",
        "INCORRECT": "❌",
        "UNKNOWN": "❓",
    }
    col1, col2 = st.columns(2)
    col1.metric("Bugs Found", bug_count)
    col2.metric("Fix Status", f"{verdict_icons.get(verdict, '❓')} {verdict}")

    with st.expander("📋 Step 1 — Code Analysis", expanded=True):
        st.write(res["analysis"])
        st.code(res["analysis"], language="text")

    with st.expander("🐛 Step 2 — Bugs Identified", expanded=True):
        st.write(res["bugs"])
        st.code(res["bugs"], language="text")

    with st.expander("🔧 Step 3 — Proposed Fix", expanded=True):
        st.write(res["fix"])
        st.caption("Fixed code (copy-ready):")
        st.code(extract_code_block(res["fix"]), language="python")

    with st.expander("✅ Step 4 — Verification", expanded=True):
        if verdict == "VERIFIED":
            st.success(res["verification"])
        elif verdict == "PARTIAL":
            st.warning(res["verification"])
        else:
            st.error(res["verification"])
        st.code(res["verification"], language="text")

# ---------------------------------------------------------------------------
# Past investigations
# ---------------------------------------------------------------------------
if len(st.session_state.history) > 1:
    st.divider()
    st.subheader("Past Investigations")
    for i, item in enumerate(st.session_state.history[1:], 1):
        label = (
            f"Investigation #{len(st.session_state.history) - i} — "
            f"{item['bug_count']} bug(s) · Fix: {item['verdict']}"
        )
        with st.expander(label):
            st.code(item["code"], language="python")

# ---------------------------------------------------------------------------
# Developer debug panel
# ---------------------------------------------------------------------------
with st.expander("🛠 Developer Debug Info"):
    st.write("Investigations this session:", len(st.session_state.history))
    log_path = "app.log"
    if os.path.exists(log_path):
        with open(log_path) as f:
            recent = f.readlines()[-30:]
        st.code("".join(recent), language="text")
    else:
        st.write("No log file yet — run an investigation first.")

st.divider()
st.caption("Powered by Google Gemini (free tier) · Built with Streamlit")
