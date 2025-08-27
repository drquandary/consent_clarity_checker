import textstat
from typing import Dict

def compute_readability(text: str) -> Dict[str, object]:
    """
    Compute the Flesch‑Kincaid Grade Level for the given text and provide a simple suggestion.

    Returns a dictionary with:
        - grade_level: float – the computed grade level
        - suggestion: str – recommendation based on the grade level
    """
    # Ensure we have a non‑empty string
    if not text:
        return {"grade_level": None, "suggestion": "No text provided."}

    # Compute grade level using textstat
    grade = textstat.flesch_kincaid_grade(text)

    # Simple suggestion logic
    if grade is None:
        suggestion = "Unable to compute readability."
    elif grade > 12:
        suggestion = "Consider simplifying the language for better readability."
    else:
        suggestion = "Readability is acceptable."

    return {"grade_level": grade, "suggestion": suggestion}