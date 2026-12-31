"""Streamlit UI for the AI video interviewer.

Shows one interview question at a time, scores each answer with Groq
using the same rubric as score_answer.py, shows the JSON score after
each answer, and prints a summary table at the end.

Run:  streamlit run src/app.py
Requires GROQ_API_KEY in the environment.
"""

import json
import os
import urllib.request
from pathlib import Path

import streamlit as st
from groq import Groq

# Same questions and rubric as score_answer.py — keep them in sync.
QUESTIONS = [
    "Explain what RAG is and when you would use it instead of fine-tuning.",
    "What is an AI agent, and how is it different from a plain LLM call?",
    "Walk me through how you would build a simple chatbot using an LLM.",
    "What is a vector database, and why is it used in RAG?",
    "Tell me about a project you built with AI and what went wrong in it.",
]
RUBRIC = (
    "Score the answer from 0 to 5 on Technical Accuracy, Clarity, "
    "Structure, Depth. Return JSON only."
)
MODEL = "openai/gpt-oss-120b"
RESULTS_PATH = Path("data/results.json")


POLLINATIONS_URL = "https://text.pollinations.ai/openai"


@st.cache_resource
def get_client():
    """Groq client if GROQ_API_KEY is set, else None (use Pollinations)."""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return None
    return Groq(api_key=api_key)


def _parse_json(text: str) -> dict:
    """Parse JSON, tolerating markdown code fences some models add."""
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
    return json.loads(text)


def _ask_groq(question: str, answer: str) -> dict:
    client = get_client()
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": RUBRIC},
            {"role": "user", "content": f"Question: {question}\nAnswer: {answer}"},
        ],
        response_format={"type": "json_object"},
    )
    return _parse_json(resp.choices[0].message.content)


def _ask_pollinations(question: str, answer: str) -> dict:
    """Free fallback — Pollinations needs no API key."""
    payload = json.dumps({
        "model": "openai",
        "messages": [
            {"role": "system", "content": RUBRIC},
            {"role": "user", "content": f"Question: {question}\nAnswer: {answer}"},
        ],
    }).encode()
    req = urllib.request.Request(
        POLLINATIONS_URL, data=payload, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=90) as r:
        data = json.loads(r.read())
    return _parse_json(data["choices"][0]["message"]["content"])


def score_answer(question: str, answer: str) -> dict:
    """Same scoring as score_answer.py — Groq if keyed, else Pollinations."""
    if get_client() is not None:
        try:
            return _ask_groq(question, answer)
        except Exception as e:
            st.warning(f"Groq failed ({e}); falling back to Pollinations.")
    return _ask_pollinations(question, answer)


def init_state():
    if "idx" not in st.session_state:
        st.session_state.idx = 0          # which question is on screen
        st.session_state.answers = []     # [{question, answer, score}]
        st.session_state.pending = None   # score waiting for "Next" click


def save_results(results: list[dict]):
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(RESULTS_PATH, "w") as f:
        json.dump(results, f, indent=2)


def main():
    st.set_page_config(page_title="AI Video Interviewer", page_icon="🎙️")
    st.title("AI Video Interviewer")
    init_state()

    idx = st.session_state.idx
    total = len(QUESTIONS)

    if idx >= total:
        # --- Summary -----------------------------------------------------
        st.success("Interview complete!")
        results = st.session_state.answers

        rows = []
        for i, r in enumerate(results, 1):
            s = r["score"]
            # Flatten one level so each rubric dimension becomes a column.
            flat = (
                {k: v for k, v in s.items() if isinstance(v, (int, float))}
                if isinstance(s, dict)
                else {"score": s}
            )
            rows.append({"Q": i, **flat})

        st.dataframe(rows, use_container_width=True)

        with st.expander("See all answers and raw scores"):
            for i, r in enumerate(results, 1):
                st.markdown(f"**Q{i}.** {r['question']}")
                st.write(r["answer"])
                st.json(r["score"])

        if st.button("Restart interview"):
            st.session_state.clear()
            st.rerun()

    elif st.session_state.pending is not None:
        # --- Show the JSON score for the answer just submitted -----------
        last = st.session_state.answers[-1]
        st.subheader(f"Score for question {idx + 1}")
        st.json(last["score"])
        st.write(f"**Your answer:** {last['answer']}")

        if st.button("Next question", type="primary"):
            st.session_state.pending = None
            st.session_state.idx += 1
            st.rerun()

    else:
        # --- One question at a time --------------------------------------
        st.progress(idx / total, text=f"Question {idx + 1} of {total}")
        st.subheader(f"Question {idx + 1}")
        st.write(QUESTIONS[idx])

        answer = st.text_area(
            "Your answer",
            height=150,
            key=f"answer_{idx}",
            placeholder="Type your answer here…",
        )

        if st.button("Next", type="primary", disabled=not answer.strip()):
            with st.spinner("Scoring your answer…"):
                score = score_answer(QUESTIONS[idx], answer.strip())
            st.session_state.answers.append(
                {"question": QUESTIONS[idx], "answer": answer.strip(), "score": score}
            )
            st.session_state.pending = score
            save_results(st.session_state.answers)
            st.rerun()

    # Keep results.json in sync after every scored answer.
    if st.session_state.answers:
        save_results(st.session_state.answers)


if __name__ == "__main__":
    main()
