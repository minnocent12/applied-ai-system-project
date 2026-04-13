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
git clone https://github.com/minnocent12/applied-ai-system-project.git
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

All 23 tests cover:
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

Default is `gemini-2.5-flash`. For higher limits (1,500 req/day) use `gemini-2.0-flash` — requires an API key from [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey).

---

## 🧠 Design Decisions

**Sequential agentic loop over a single prompt**  
The biggest design choice was splitting the work across four dedicated steps (analyze → identify → fix → verify) rather than asking Gemini one big question. Each step gets a focused system prompt and receives the previous step's output as context. This significantly improves accuracy — the model is less likely to hallucinate a fix when it has already reasoned through the intent and bugs separately. The trade-off is latency and API call count: four calls per investigation instead of one.

**Free-tier Gemini API**  
Choosing the Google Gemini free tier (20 req/day on `gemini-2.5-flash`, 1,500 req/day on `gemini-2.0-flash`) makes the project runnable by anyone without a billing account. The trade-off is hitting quota limits during rapid testing, which required adding retry-friendly error handling in the UI.

**Guardrails before the first API call**  
Input is validated locally (empty check, minimum length, 200-line cap) before any network call is made. This keeps costs low and prevents the model from wasting a response on nonsense input. The trade-off is that the 200-line limit excludes large files — a deliberate scope decision for a demo tool.

**Mocked tests — no API key required**  
All 23 tests use `unittest.mock.patch` to replace the Gemini calls with fixed strings. This means the test suite runs instantly on any machine, including CI, without credentials. The trade-off is that the mocks don't catch prompt-quality regressions — those require manual end-to-end testing.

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

---

## ⚖️ Reflection and Ethics

**Limitations and biases in the system**

The agent inherits the biases of the underlying model. Gemini was trained predominantly on English-language code and documentation, so it performs best on conventional Python idioms and may misdiagnose bugs in unconventional or domain-specific code. The system also has a structural bias toward finding bugs: the Identify step is prompted to list every bug it sees, which means it will occasionally flag stylistic choices or working code as errors (false positives). The 200-line input cap is a practical guardrail but excludes real-world functions that legitimately need more context to analyze correctly. Finally, the Verify step asks the same model to critique its own fix — a model with a systematic reasoning error will make that same error in both the Fix and Verify steps, so `VERIFIED` is not a guarantee of correctness.

**Potential for misuse and prevention**

The most direct misuse would be submitting code that contains secrets — API keys, passwords, or personal data — and having that content sent to a third-party API (Google). The current guardrails do not scan for credential patterns; a future version should. A subtler misuse is over-reliance: a developer who blindly applies every `VERIFIED` fix without reading it is outsourcing judgment to a model that can be confidently wrong. The UI addresses this by displaying the full reasoning at every step so the user can read before applying, but that only helps if the user actually reads it. There is also the risk of using the tool to obfuscate intentionally malicious code as "debugging" — the system has no way to detect that intent. Input length and rate limits reduce the blast radius but do not eliminate the risk.

**What surprised me while testing**

The most surprising finding was how sensitive the Identify step was to variable naming. Snippets with descriptive names (`calculate_average`, `user_balance`) produced detailed, accurate bug reports. Nearly identical logic with single-letter variables (`def f(x): return x/y`) caused the model to misread intent entirely and report the wrong bug — or miss bugs altogether. This was not a failure of the model's reasoning ability but of the context it had to reason from. It reinforced that AI debugging tools amplify the quality of the code they receive; they do not compensate for it.

**Collaboration with AI during this project**

AI was used throughout this project as a design partner, not just a code generator.

*One instance where the AI suggestion was genuinely helpful:* When designing the agentic loop, I asked the AI whether to use one large prompt or break the task into steps. It explained that single-shot prompts asking a model to simultaneously understand, find, fix, and verify bugs tend to collapse into shallow responses because each task competes for the model's attention. It recommended separate system prompts per step so each instruction could be precise and unambiguous. That suggestion directly shaped the four-step architecture and measurably improved output quality.

*One instance where the AI suggestion was flawed:* During an early refactor, the AI suggested moving the difficulty-range logic from `app.py` into `logic_utils.py` — a clean separation of concerns. The move itself was correct, but the AI silently preserved the original bug: Hard mode had a range of `(1, 50)`, which was easier than Normal `(1, 100)`. The refactor looked right, the app ran without errors, and the bug would have shipped undetected. Pytest caught it. The lesson: AI-assisted refactors require the same test coverage as manual ones — the model optimizes for "code that runs," not "code that is correct."
