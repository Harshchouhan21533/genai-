from telecom_tutor import grader


def test_fallback_grader_simple_match():
    q = {
        "reference_answer": "Frequency reuse is using the same frequencies in separated cells to increase capacity.",
        "concepts": ["frequency reuse", "capacity", "interference"],
    }
    user = "Frequency reuse allows reuse of channels in separated cells to increase capacity and reduce interference."
    res = grader.evaluate(q, user)
    assert res["score"] > 0
    assert isinstance(res["missed_concepts"], list)
