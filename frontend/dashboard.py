import os
import pandas as pd
import requests
import streamlit as st

API_BASE_URL = os.getenv("LEARNOS_API_URL", "http://127.0.0.1:8000")
API_KEY = os.getenv("LEARNOS_API_KEY", "")

st.set_page_config(page_title="LearnOS – AI Learning Intelligence", layout="wide")
st.title("LearnOS – AI Learning Intelligence Platform")
st.caption("Personalized Study Plans • Quizzes • Doubt Solver • Performance Analytics & Predictions")

with st.sidebar:
    st.header("Connection & Security")
    api_url = st.text_input("Backend URL", value=API_BASE_URL)
    api_key = st.text_input("X-API-Key", value=API_KEY, type="password")

headers = {"X-API-Key": api_key.strip()} if api_key.strip() else {}


def call_api(method: str, path: str, payload: dict | None = None):
    url = f"{api_url.rstrip('/')}{path}"
    try:
        if method == "GET":
            resp = requests.get(url, headers=headers, timeout=30)
        else:
            resp = requests.post(url, json=payload, headers=headers, timeout=45)
        if resp.status_code >= 400:
            st.error(f"Error {resp.status_code}: {resp.text}")
            return None
        return resp.json()
    except requests.RequestException as exc:
        st.error(f"Backend se connect nahi ho paaya: {exc}")
        return None


tab1, tab2, tab3, tab4 = st.tabs(
    ["Study Plan", "Quiz & Practice", "AI Doubt Solver", "Analytics & Predictions"]
)

with tab1:
    st.subheader("AI-Generated Study Plan & Learning Path")
    topic = st.text_input("Topic / Skill", placeholder="e.g., FastAPI & Pydantic")
    col1, col2 = st.columns(2)
    with col1:
        days = st.number_input("Days", min_value=1, max_value=60, value=7)
    with col2:
        daily_hours = st.number_input("Daily Hours", min_value=0.5, max_value=12.0, value=2.0, step=0.5)

    if st.button("Generate Study Plan", type="primary"):
        if not topic.strip():
            st.warning("Pehle koi topic daalo.")
        else:
            with st.spinner("Study plan ban raha hai..."):
                data = call_api(
                    "POST",
                    "/study-plan",
                    {"topic": topic.strip(), "days": int(days), "daily_hours": float(daily_hours)},
                )
            if data:
                st.markdown(data["plan_markdown"])

with tab2:
    st.subheader("Interactive Quiz Generator & Auto-Scoring")
    q_topic = st.text_input("Quiz Topic", key="quiz_topic", placeholder="e.g., Python Lists & Dicts")
    num_q = st.slider("Number of Questions", min_value=1, max_value=10, value=5)

    if st.button("Generate Quiz"):
        if not q_topic.strip():
            st.warning("Quiz topic daalo.")
        else:
            with st.spinner("Questions generate ho rahe hain..."):
                data = call_api(
                    "POST",
                    "/quiz/generate",
                    {"topic": q_topic.strip(), "num_questions": int(num_q)},
                )
            if data and "questions" in data:
                st.session_state["quiz_data"] = data["questions"]
                st.session_state["active_quiz_topic"] = q_topic.strip()

    questions = st.session_state.get("quiz_data", [])
    if questions:
        user_choices = {}
        for idx, q in enumerate(questions):
            st.markdown(f"**Q{idx + 1}. {q.get('question', '')}**")
            opts = q.get("options", [])
            choice = st.radio(
                "Select option:",
                options=opts,
                key=f"q_{idx}",
                index=None,
            )
            user_choices[idx] = choice

        if st.button("Submit Quiz & Save Score", type="primary"):
            score = 0
            for idx, q in enumerate(questions):
                correct = str(q.get("answer", "")).strip().upper()
                chosen = str(user_choices.get(idx) or "").strip()
                if chosen.upper().startswith(correct):
                    score += 1
            total = len(questions)
            saved = call_api(
                "POST",
                "/quiz/submit",
                {
                    "topic": st.session_state.get("active_quiz_topic", q_topic.strip() or "General"),
                    "score": score,
                    "total_questions": total,
                },
            )
            if saved:
                st.success(f"Score: {score}/{total} ({saved['accuracy_pct']}%) — Analytics mein save ho gaya!")

with tab3:
    st
    