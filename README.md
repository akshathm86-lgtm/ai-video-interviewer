# ai-video-interviewer
AI video interviewer that asks role-specific questions and scores answers against a custom rubric.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
```

Set your Groq API key (get one free at https://console.groq.com):

```bash
set GROQ_API_KEY=your_key_here   # Windows
# export GROQ_API_KEY=your_key_here   # macOS/Linux
```

No key needed? Both scripts automatically fall back to Pollinations.ai,
a free AI API that requires no signup or API key.

## Run

Terminal version:

```bash
python src/score_answer.py
```

Streamlit UI:

```bash
streamlit run src/app.py
```

Then open http://localhost:8501 in your browser.

## How it works

- `src/score_answer.py` — 5-question terminal loop, scores each answer with Groq (`openai/gpt-oss-120b`) using the rubric in `eval/rubric.md`, saves to `data/results.json`.
- `src/app.py` — Streamlit version: one question at a time, text area, JSON score after each answer, summary table at the end. Same questions, rubric, and model.
