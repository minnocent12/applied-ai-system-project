# 🔍 AI Code Glitch Investigator

An AI-powered debugging assistant built with Python, Streamlit, and the Google Gemini API (free tier).  
Paste buggy Python code and a four-step AI agent will analyze it, find bugs, propose fixes, and verify its own work.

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
