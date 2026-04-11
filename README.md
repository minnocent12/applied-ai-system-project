# 🔍 AI Code Glitch Investigator

An AI-powered debugging assistant built with Python, Streamlit, and the Google Gemini API (free tier).  
Paste buggy Python code and a four-step AI agent will analyze it, find bugs, propose fixes, and verify its own work.

---

## 🕹️ Original Project — Module 1: AI-Native Programming Foundations

This project evolved from **Game Glitch Investigator: The Impossible Guesser**, built during Module 1: *AI-Native Programming Foundations — Learn to think, debug, and build like an AI-native engineer.*  
The original goal was to practice AI-native debugging workflows: an intentionally broken Streamlit number guessing game shipped with three real bugs (a resetting secret number, inverted Higher/Lower hints, and a misconfigured difficulty range) that students had to find, fix, and verify with pytest.  
It established the core habit of this module — using AI tools as a thinking partner to reason through bugs systematically, not just as an autocomplete shortcut.

---

## ✨ AI Feature: Agentic Workflow

The app uses an **agentic loop** — the AI doesn't just answer in one shot. It follows a deliberate, multi-step reasoning chain:

| Step | What happens |
|------|-------------|
| 1. Analyze | Gemini reads the code and describes its intended purpose |
| 2. Identify | Gemini lists every bug found, with line numbers and severity |
| 3. Fix | Gemini produces corrected code plus a change log |
| 4. Verify | Gemini critiques its own fix and returns VERIFIED / PARTIAL / INCORRECT |

Each step's output feeds into the next, making the agent more accurate than a single prompt. The UI streams real-time progress so you can watch each step execute.

---

## 🗺️ System Architecture

![System Architecture](assets/architecture.png)

> Regenerate the diagram any time with: `python generate_diagram.py`

**Data flow summary**

| Layer | Component | Role |
|-------|-----------|------|
| Input | `app.py` text area | User pastes buggy Python code |
| Validation | `guardrails.py` | Rejects bad input before any API call |
| Agent | `agent.py` (4 steps) | Analyze → Identify → Fix → Verify |
| AI Model | Google Gemini API | Responds to each step prompt |
| Helpers | `logic_utils.py` | Parses AI responses into structured data |
| Output | `app.py` results panel | Displays report with copy buttons |
| Human check | User reviews report | Reads, copies, and applies the fix |
| Reliability | `tests/test_agent.py` | 23 tests verify logic without a real API key |

---

## 💬 Sample Interactions

Below are three real examples showing what the agent produces for a given input.

---

### Example 1 — Off-by-one error

**Input code:**
```python
def get_last_item(items):
    return items[len(items)]
```

**Agent output (condensed):**
- **Analyze:** A function that retrieves the last element from a list using its length as the index.
- **Identify:** Bug #1 — Off-by-one error (Line 2, High). `len(items)` returns a count starting at 1, but list indices start at 0. Accessing `items[len(items)]` always raises an `IndexError`.
- **Fix:** `return items[len(items) - 1]`  *(or idiomatically: `return items[-1]`)*
- **Verify:** `VERIFIED` — The fix correctly uses index `-1` to access the last element, eliminating the IndexError on any non-empty list.

---

### Example 2 — Wrong operator causes silent logic bug

**Input code:**
```python
def is_even(n):
    return n % 2 == 1
```

**Agent output (condensed):**
- **Analyze:** A function intended to check whether an integer is even.
- **Identify:** Bug #1 — Logic error (Line 2, High). The condition `n % 2 == 1` is true when `n` is **odd**, not even. The function returns the opposite of its stated purpose for every input.
- **Fix:** `return n % 2 == 0`
- **Verify:** `VERIFIED` — Changing `== 1` to `== 0` correctly identifies even numbers. No new issues introduced.

---

### Example 3 — Multiple bugs in a small function

**Input code:**
```python
def average(numbers):
    total = 0
    for n in numbers:
        total =+ n
    return total / len(numbers)
```

**Agent output (condensed):**
- **Analyze:** A function that computes the arithmetic mean of a list of numbers.
- **Identify:**
  - Bug #1 — Semantic error, Line 4, High. `=+` is assignment followed by unary `+`, not `+=`. The accumulator never adds up — `total` is just reset to `n` on every iteration.
  - Bug #2 — Runtime error, Line 5, High. If `numbers` is empty, `len(numbers)` is 0, causing a `ZeroDivisionError`.
- **Fix:** Corrects `=+` to `+=` and wraps the division in an empty-list guard (`return 0 if not numbers else total / len(numbers)`).
- **Verify:** `VERIFIED` — Both bugs are resolved. The accumulator now works correctly and empty input is handled safely.

---

## 🚀 Setup

### 1. Clone and enter the project

```bash
git clone <repo-url>
cd applied-ai-system-project
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get a free Gemini API key

1. Go to **https://aistudio.google.com/app/apikey**
2. Click **"Create API key"** and copy it

### 5. Add the key to the project

```bash
cp .env.example .env
# Open .env and replace  your-gemini-api-key-here  with your real key
```

### 6. Run the app

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## 🧪 Running Tests

```bash
pytest tests/ -v
```

All 22 tests cover:
- Input validation and guardrails
- Response parsing helpers
- The full agentic loop (API calls are mocked — no key required for tests)

---

## 📂 Project Structure

```
├── app.py            # Streamlit UI — real-time step-by-step investigation display
├── agent.py          # Agentic loop: analyze → identify → fix → verify
├── logic_utils.py    # Response parsing helpers (code extraction, bug counting, verdict parsing)
├── guardrails.py     # Input validation, logging, error handling
├── requirements.txt  # Python dependencies
├── .env.example      # API key template
├── app.log           # Auto-generated API call log (git-ignored)
└── tests/
    └── test_agent.py # 22 pytest tests
```

---

## 🛡️ Guardrails & Logging

- **Input validation**: rejects empty input, snippets under 10 characters, or files over 200 lines
- **Logging**: every API call is logged to `app.log` with timestamp, model, and token counts
- **Error handling**: API timeouts and unexpected errors are caught and surfaced in the UI without crashing

---

## 🔧 Configuration

Override the default model via `.env`:

```
GEMINI_MODEL=gemini-2.0-flash-lite
```

Default is `gemini-2.0-flash` — fast, free tier, 1,500 requests/day.

---

## 🧠 Design Decisions

**Sequential agentic loop over a single prompt**  
The biggest design choice was splitting the work across four dedicated steps (analyze → identify → fix → verify) rather than asking Gemini one big question. Each step gets a focused system prompt and receives the previous step's output as context. This significantly improves accuracy — the model is less likely to hallucinate a fix when it has already reasoned through the intent and bugs separately. The trade-off is latency and API call count: four calls per investigation instead of one.

**Free-tier Gemini API**  
Choosing the Google Gemini free tier (20 req/day on `gemini-2.5-flash`, 1,500 req/day on `gemini-2.0-flash`) makes the project runnable by anyone without a billing account. The trade-off is hitting quota limits during rapid testing, which required adding retry-friendly error handling in the UI.

**Guardrails before the first API call**  
Input is validated locally (empty check, minimum length, 200-line cap) before any network call is made. This keeps costs low and prevents the model from wasting a response on nonsense input. The trade-off is that the 200-line limit excludes large files — a deliberate scope decision for a demo tool.

**Mocked tests — no API key required**  
All 22 tests use `unittest.mock.patch` to replace the Gemini calls with fixed strings. This means the test suite runs instantly on any machine, including CI, without credentials. The trade-off is that the mocks don't catch prompt-quality regressions — those require manual end-to-end testing.

**Streamlit for the UI**  
Streamlit let the UI be built entirely in Python without any HTML/CSS/JavaScript. The trade-off is limited control over layout and the stateless re-run model, which required careful use of `st.session_state` to preserve step results across interactions.

---

## 🧪 Testing Summary

> **Result: 23 out of 23 tests passed.** All API calls are mocked so the suite runs without a Gemini key in under 3 seconds. The agent handled well-formed code reliably; accuracy dropped when input lacked context (e.g., a single expression with no variable names or comments), where the Identify step occasionally missed severity classification.

**What was tested**

| Area | Tests | Approach |
|------|-------|----------|
| Input validation (`guardrails.py`) | 6 | Edge cases: empty, whitespace-only, too short, over 200 lines, exactly at limit |
| Response parsing (`extract_code_block`) | 3 | Fenced Python block, plain fence, no fence at all |
| Bug counting (`count_bugs_mentioned`) | 5 | Zero bugs, numbered list format, `Bug #N` format |
| Verdict parsing (`parse_verification_verdict`) | 5 | All three verdicts, unknown text, case-insensitivity |
| Agentic loop (`investigate_glitch`) | 4 | Return shape, value types, exact call count (4), error propagation |

**Reliability methods used**

- **Automated unit tests** — 23 pytest tests covering guardrails, response parsers, and the full agentic loop
- **Logging** — every API call is written to `app.log` with timestamp, model name, input/output token counts, step name, and status; errors log type and message
- **Input guardrails** — three validation rules (empty, too short, too long) reject bad input before any API call is made, preventing wasted quota
- **Self-verification step** — the agent's fourth step asks Gemini to critique its own fix and return `VERIFIED / PARTIAL / INCORRECT`, adding a layer of AI-assisted quality control
- **Human evaluation** — sample outputs (see [Sample Interactions](#-sample-interactions) above) were reviewed manually to confirm the agent's reasoning was accurate and actionable

**What worked well**  
Mocking `_call_gemini` at the module level was clean and reliable — tests are fast and require zero external dependencies. Separating parsing logic into `logic_utils.py` made each helper trivially testable in isolation.

**What didn't work as expected**  
The free-tier rate limit (20 req/day for `gemini-2.5-flash`) caused repeated `429 RESOURCE_EXHAUSTED` errors during development when running multiple investigations back-to-back. Switching the default to `gemini-2.0-flash` (1,500 req/day) resolved this for normal use.

**What I learned**  
Testing AI-powered code is fundamentally different from testing pure functions. Mocks verify the *structure* of the agent loop, but they cannot verify whether the prompts produce useful responses. Meaningful quality assurance requires real API calls with human review — a gap automated tests alone cannot close.

---

## 💡 Reflection

**What this project taught me about AI**  
The most surprising insight was how much prompt design matters. Small wording changes in the system instructions — like telling the model *not* to identify bugs during the analysis step — produced dramatically more structured outputs. AI systems aren't just smart black boxes; they respond predictably to clear constraints and role definitions.

**What this project taught me about problem-solving**  
Breaking a hard problem (debug this code) into smaller, ordered sub-problems (understand → find → fix → verify) is a strategy that works for both humans and AI models. The agentic loop is essentially the scientific method applied to code: observe, hypothesize, test, confirm. Designing the system this way made each failure mode easier to isolate and fix.

**What I would do differently**  
I would add streaming output earlier — showing the model's response token-by-token makes the wait feel shorter and gives the user immediate feedback. I would also add a confidence score to the verify step so users know when a `PARTIAL` verdict is close to `VERIFIED` versus fundamentally broken.

**Biggest takeaway**  
AI is most powerful when it's given a well-defined role, a specific task, and the output of prior reasoning as context. Vague prompts produce vague answers. Structured, sequential workflows produce results you can actually ship.
