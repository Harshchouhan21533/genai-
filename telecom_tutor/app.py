import json
import streamlit as st
from pathlib import Path
from telecom_tutor import grader


ROOT = Path(__file__).parent
ASSESSMENTS = ROOT / "assessments.json"


@st.cache_data
def load_assessments():
    with open(ASSESSMENTS, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    st.title("Telecom Tutor — AI-driven Assessment")
    data = load_assessments()
    plans = data.get("assessments", [])

    plan_titles = [p["title"] for p in plans]
    choice = st.sidebar.selectbox("Choose Plan Details", plan_titles)
    plan = next(p for p in plans if p["title"] == choice)

    st.header(plan["title"])
    st.write(plan.get("description", ""))

    for q in plan.get("questions", []):
        st.subheader(q.get("id") + ": " + q.get("prompt"))
        ans = st.text_area(f"Your answer ({q.get('id')})", key=q.get("id"))
        if st.button(f"Submit {q.get('id')}", key=f"btn_{q.get('id')}"):
            with st.spinner("Evaluating..."):
                result = grader.evaluate(q, ans)
            st.markdown(f"**Score:** {result.get('score')}")
            st.markdown(f"**Correct:** {result.get('correct')}\n\n")
            st.markdown("**Feedback:**")
            st.write(result.get("feedback"))
            st.markdown("**Explanation / Teaching Notes:**")
            st.write(result.get("explanation"))
            missed = result.get("missed_concepts", [])
            if missed:
                st.markdown("**Missed Concepts:**")
                for m in missed:
                    st.write(f"- {m}")


if __name__ == "__main__":
    main()
