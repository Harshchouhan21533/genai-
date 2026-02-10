import os
import json
from typing import Dict, Any

try:
    import openai
except Exception:
    openai = None
try:
    import requests
except Exception:
    requests = None


def _llm_grade(prompt: str, model: str = "gpt-4o-mini") -> Dict[str, Any]:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key or not openai:
        raise RuntimeError("LLM not available")
    openai.api_key = api_key
    resp = openai.ChatCompletion.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are an expert telecom instructor. Respond only in JSON."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
        max_tokens=800,
    )
    text = resp.choices[0].message.content.strip()
    try:
        return json.loads(text)
    except Exception:
        # If model returned something else, wrap it
        return {"raw": text}


def _google_grade(prompt: str, model: str = "text-bison-001") -> Dict[str, Any]:
    """Send prompt to Google's Generative API (Gemini/Text-Bison) using an API key.

    This uses the public REST endpoint with an API key provided via
    `GEMINI_API_KEY` or `GOOGLE_API_KEY` environment variable.
    """
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key or not requests:
        raise RuntimeError("Google Generative API not available")

    url = f"https://generativelanguage.googleapis.com/v1beta2/models/{model}:generateText?key={key}"
    body = {"prompt": {"text": prompt}, "temperature": 0.2, "max_output_tokens": 800}
    resp = requests.post(url, json=body, timeout=20)
    resp.raise_for_status()
    data = resp.json()

    # Try to extract the generated text from common response shapes
    text = None
    if isinstance(data, dict):
        # v1beta2: sometimes top-level 'candidates'
        if "candidates" in data and isinstance(data["candidates"], list):
            text = data["candidates"][0].get("output", data["candidates"][0].get("content"))
        # nested under 'output'
        elif "output" in data and isinstance(data["output"], dict):
            out = data["output"]
            if "candidates" in out and isinstance(out["candidates"], list):
                text = out["candidates"][0].get("content")
    if text is None:
        text = json.dumps(data)

    try:
        return json.loads(text)
    except Exception:
        return {"raw": text}


def _fallback_grade(reference: str, answer: str, concepts: list) -> Dict[str, Any]:
    ref = reference.lower()
    ans = answer.lower()
    score = 0.0
    matched = 0
    for c in concepts:
        if c.lower() in ans:
            matched += 1
    if concepts:
        score = matched / len(concepts)
    else:
        score = 1.0 if ref.strip() == ans.strip() else 0.0

    feedback = "Looks good." if score > 0.7 else "Partial or incorrect — see suggestions below."
    missed = [c for c in concepts if c.lower() not in ans]
    explanation = (
        "Key missing concepts: " + ", ".join(missed) if missed else "Answer covers main concepts."
    )
    return {
        "score": round(score, 3),
        "correct": score > 0.7,
        "feedback": feedback,
        "explanation": explanation,
        "missed_concepts": missed,
    }


def evaluate(question: Dict[str, Any], user_answer: str) -> Dict[str, Any]:
    """Evaluate a single question dict (from assessments.json) and return structured feedback.

    Attempts to use an LLM if OPENAI_API_KEY is set; otherwise uses a conservative fallback grader.
    """
    reference = question.get("reference_answer", "")
    concepts = question.get("concepts", [])

    prompt = (
        "Evaluate the student's answer against the reference. Respond only in JSON with keys: "
        "score (0-1), correct (bool), feedback (short), explanation (detailed), missed_concepts (list).\n\n"
        "Reference Answer:\n" + reference + "\n\n"
        "Student Answer:\n" + user_answer + "\n\n"
        "List the telecom concepts the student missed from: " + ", ".join(concepts)
    )

    try:
        # Try OpenAI first (if key present), then Google Gemini/Generative if provided
        try:
            result = _llm_grade(prompt)
        except Exception:
            result = _google_grade(prompt)
        # Validate minimal fields
        if isinstance(result, dict) and "score" in result:
            return result
    except Exception:
        pass

    # fallback
    return _fallback_grade(reference, user_answer, concepts)


if __name__ == "__main__":
    # quick local test
    q = {
        "prompt": "Explain the purpose of a handover...",
        "reference_answer": "A handover transfers an active call ... soft handover...",
        "concepts": ["handover", "hard handover", "soft handover"],
    }
    print(evaluate(q, "A handover transfers call. Hard handover is break before make."))
