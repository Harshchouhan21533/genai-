# Telecom Tutor — AI-driven Assessment Bot

Minimal interactive Streamlit app that evaluates telecom-domain answers using an LLM and provides targeted explanations and remediation suggestions.

Quick start

1. Create a Python virtual environment and install deps:

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

pip install -r requirements.txt
```

2. Set your OpenAI API key (optional — app falls back to a simple grader when not set):

```bash
setx OPENAI_API_KEY "your_api_key_here"
# restart your shell after setx
```

3. Run the app:

```bash
streamlit run "c:/Users/dell/OneDrive/Desktop/telecom tutor/telecom_tutor/app.py"
```

Files

- `telecom_tutor/app.py`: Streamlit frontend
- `telecom_tutor/grader.py`: LLM wrapper and fallback grader
- `telecom_tutor/assessments.json`: sample Plan Details/questions
- `requirements.txt`: Python dependencies

Next steps

- Connect a persistent user store, add more assessments, or swap the frontend.
