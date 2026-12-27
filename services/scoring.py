import json

QUESTION_WEIGHTS = {
    "Multiple choice": 1.0,
    "True/False": 1.0,
    "Short answer": 1.0,
    "Scenario": 1.0,
}

def score_objective(answer: str, correct_answer: str, question_type: str) -> tuple[float, str]:
    answer_normalized = " ".join(answer.strip().lower().split())
    correct_normalized = " ".join(correct_answer.strip().lower().split())
    if question_type in ("Multiple choice", "True/False"):
        passed = answer_normalized == correct_normalized
    else:
        expected_terms = [term for term in correct_normalized.split(";") if term]
        if len(expected_terms) == 1:
            passed = answer_normalized == correct_normalized
        else:
            matched = sum(term.strip() in answer_normalized for term in expected_terms)
            passed = matched >= max(1, len(expected_terms) * 0.6)
    if passed:
        return 100.0, f"Correct: {correct_answer}"
    return 0.0, f"Incorrect. The expected answer is: {correct_answer}"

def score_written(answer: str, rubric_keywords: list[str]) -> tuple[float, str]:
    normalized = answer.strip().lower()
    dimensions = {
        "technical correctness": sum(keyword.lower() in normalized for keyword in rubric_keywords[:2]),
        "conceptual understanding": sum(keyword.lower() in normalized for keyword in rubric_keywords[2:4]),
        "completeness": len(normalized.split()) >= 25,
        "practical application": any(word in normalized for word in ("for example", "deploy", "configure", "monitor", "lab", "kubernetes")),
        "clarity": len(normalized.split()) >= 12,
    }
    score = sum([
        20 if dimensions["technical correctness"] >= 1 else 0,
        20 if dimensions["conceptual understanding"] >= 1 else 0,
        20 if dimensions["completeness"] else 0,
        20 if dimensions["practical application"] else 0,
        20 if dimensions["clarity"] else 0,
    ])
    missing = [name for name, met in dimensions.items() if not met]
    feedback = "Meets the transparent written-answer rubric." if not missing else "Needs more evidence for: " + ", ".join(missing) + "."
    return float(score), feedback

def parse_options(raw: str) -> list[str]:
    try:
        return json.loads(raw) if raw else []
    except json.JSONDecodeError:
        return []
