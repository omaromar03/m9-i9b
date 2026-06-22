import re
from .shapes import ShapeId


CUISINES = {
    "Asian", "Cantonese", "Chinese", "European", "Italian",
    "Sichuan", "Tuscan", "World",
}

INGREDIENTS = {
    "basil", "garlic", "ginger", "herb", "peppercorn",
    "spice", "szechuanPeppercorn", "tomato",
}

TECHNIQUES = {
    "braise", "saute", "stir-fry", "wok",
}

DIRECT_CUISINES = {"Italian", "Sichuan", "Tuscan", "Cantonese"}
HIERARCHICAL_CUISINES = {"Asian", "Chinese", "European", "World"}


def _find_vocab_match(question_lower: str, vocab: set[str]) -> str | None:
    for word in vocab:
        if word.lower() in question_lower:
            return word
    return None


def detect_shape(question: str) -> ShapeId | None:
    q_lower = question.lower().strip()

    cuisine_match = _find_vocab_match(q_lower, CUISINES)
    ingredient_match = _find_vocab_match(q_lower, INGREDIENTS)

    has_use = re.search(r"\b(use|uses|using|with)\b", q_lower)
    has_author = "by author" in q_lower or re.search(r"\bby\s+[a-z]", q_lower)
    has_negation = "but not" in q_lower or " without " in q_lower

    if "optionally tagged" in q_lower or "optional" in q_lower:
        return ShapeId.Q15

    if has_negation and has_use:
        return ShapeId.Q14

    if "or any subtype" in q_lower or "or any kind" in q_lower or "or any type" in q_lower:
        return ShapeId.Q13

    if "authors of" in q_lower and cuisine_match:
        return ShapeId.Q12

    if "ingredients used in" in q_lower and cuisine_match:
        return ShapeId.Q11

    if re.search(r"under\s+\d+\s*minutes", q_lower):
        return ShapeId.Q10

    if ("ranked by popularity" in q_lower or "most popular" in q_lower) and cuisine_match:
        return ShapeId.Q9

    if has_author and has_use and ingredient_match:
        return ShapeId.Q8

    if ("require" in q_lower or "requires" in q_lower) and _find_vocab_match(q_lower, TECHNIQUES):
        return ShapeId.Q7

    if cuisine_match and ingredient_match and has_use:
        if cuisine_match in DIRECT_CUISINES:
            return ShapeId.Q5
        if cuisine_match in HIERARCHICAL_CUISINES:
            return ShapeId.Q6

    if cuisine_match:
        if cuisine_match in DIRECT_CUISINES:
            return ShapeId.Q3
        if cuisine_match in HIERARCHICAL_CUISINES:
            return ShapeId.Q4

    if has_author:
        return ShapeId.Q2

    if ingredient_match and has_use:
        return ShapeId.Q1

    return None
