"""Slot extraction — fill the named slots a shape's Cypher template needs.

Each shape in `shapes.CANONICAL_CYPHER` carries `$param` placeholders.
Your `extract_slots(question, shape)` returns a dict whose keys are the
parameter names the template expects.
"""

import re
from .shapes import ShapeId

# Vocabulary lists (same as in intent.py)
CUISINES = {
    "Asian": "Asian",
    "Cantonese": "Cantonese",
    "Chinese": "Chinese",
    "European": "European",
    "Italian": "Italian",
    "Sichuan": "Sichuan",
    "Tuscan": "Tuscan",
    "World": "World",
}

INGREDIENTS = {
    "basil": "basil",
    "garlic": "garlic",
    "ginger": "ginger",
    "herb": "herb",
    "peppercorn": "peppercorn",
    "spice": "spice",
    "szechuanPeppercorn": "szechuanPeppercorn",
    "tomato": "tomato",
}

TECHNIQUES = {
    "braise": "braise",
    "saute": "saute",
    "stir-fry": "stir-fry",
    "wok": "wok",
}

AUTHORS = {
    "Maria Rossi": "Maria Rossi",
    "Julia Chen": "Julia Chen",
    "Li Wei": "Li Wei",
    "Antonio B": "Antonio B",
}

# Load spaCy model once (optional fallback)
nlp = None
try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
except Exception:
    pass


def _find_cuisine(question: str) -> str | None:
    """Find a cuisine name in the question (case-insensitive)."""
    q_lower = question.lower()
    for canonical, slug in CUISINES.items():
        if slug.lower() in q_lower:
            return canonical
    return None


def _find_ingredient(question: str) -> str | None:
    """Find an ingredient name in the question (case-insensitive)."""
    q_lower = question.lower()
    for canonical, slug in INGREDIENTS.items():
        if slug.lower() in q_lower:
            return canonical
    return None


def _find_technique(question: str) -> str | None:
    """Find a technique name in the question (case-insensitive)."""
    q_lower = question.lower()
    for canonical, slug in TECHNIQUES.items():
        if slug.lower() in q_lower:
            return canonical
    return None


def _find_author(question: str) -> str | None:
    """Find an author name using vocabulary match or spacy NER."""
    # Try vocabulary match first
    q_lower = question.lower()
    for canonical, slug in AUTHORS.items():
        if slug.lower() in q_lower:
            return canonical
    
    # Fall back to spacy NER if available
    if nlp is not None:
        try:
            doc = nlp(question)
            for ent in doc.ents:
                if ent.label_ == "PERSON":
                    return ent.text
        except Exception:
            pass
    
    return None


def extract_slots(question: str, shape: ShapeId) -> dict:
    """Extract slot values for the given shape from the question text.

    Return a dict whose keys EXACTLY match the `$param` names in
    shapes.CANONICAL_CYPHER[shape]. Returning a slot dict missing a
    required parameter will surface as a Neo4j ParameterMissing error
    at query time — that is fail-loud and desired.

    Values must be the canonical form the KG uses (e.g., 'Italian' not
    'italian'; 'ginger' not 'Ginger'). Match against the schema vocabulary
    rather than echoing the surface form of the question.
    """
    slots = {}
    
    if shape == ShapeId.Q1:  # USES_INGREDIENT
        ingredient = _find_ingredient(question)
        if ingredient:
            slots["ingredient"] = ingredient
    
    elif shape == ShapeId.Q2:  # BY_AUTHOR
        author = _find_author(question)
        if author:
            slots["author"] = author
    
    elif shape == ShapeId.Q3:  # OF_CUISINE (direct)
        cuisine = _find_cuisine(question)
        if cuisine:
            slots["cuisine"] = cuisine
    
    elif shape == ShapeId.Q4:  # OF_CUISINE (hierarchy)
        cuisine = _find_cuisine(question)
        if cuisine:
            slots["cuisine"] = cuisine
    
    elif shape == ShapeId.Q5:  # OF_CUISINE + USES_INGREDIENT
        cuisine = _find_cuisine(question)
        ingredient = _find_ingredient(question)
        if cuisine:
            slots["cuisine"] = cuisine
        if ingredient:
            slots["ingredient"] = ingredient
    
    elif shape == ShapeId.Q6:  # OF_CUISINE (hierarchy) + USES_INGREDIENT
        cuisine = _find_cuisine(question)
        ingredient = _find_ingredient(question)
        if cuisine:
            slots["cuisine"] = cuisine
        if ingredient:
            slots["ingredient"] = ingredient
    
    elif shape == ShapeId.Q7:  # REQUIRES_TECHNIQUE
        technique = _find_technique(question)
        if technique:
            slots["technique"] = technique
    
    elif shape == ShapeId.Q8:  # BY_AUTHOR + USES_INGREDIENT
        author = _find_author(question)
        ingredient = _find_ingredient(question)
        if author:
            slots["author"] = author
        if ingredient:
            slots["ingredient"] = ingredient
    
    elif shape == ShapeId.Q9:  # OF_CUISINE + popularity ranking
        cuisine = _find_cuisine(question)
        if cuisine:
            slots["cuisine"] = cuisine
    
    elif shape == ShapeId.Q10:  # prepMinutes filter
        match = re.search(r"under\s+(\d+)\s*minutes", question, re.IGNORECASE)
        if match:
            slots["max_minutes"] = int(match.group(1))
    
    elif shape == ShapeId.Q11:  # ingredients used in cuisine
        cuisine = _find_cuisine(question)
        if cuisine:
            slots["cuisine"] = cuisine
    
    elif shape == ShapeId.Q12:  # authors of cuisine (hierarchy)
        cuisine = _find_cuisine(question)
        if cuisine:
            slots["cuisine"] = cuisine
    
    elif shape == ShapeId.Q13:  # ingredient hierarchy
        ingredient = _find_ingredient(question)
        if ingredient:
            slots["ingredient"] = ingredient
    
    elif shape == ShapeId.Q14:  # negation: use X but not Y
        # Split on "but not" or "without"
        if "but not" in question.lower():
            parts = re.split(r"\bbut\s+not\b", question, flags=re.IGNORECASE)
        elif "without" in question.lower():
            parts = re.split(r"\bwithout\b", question, flags=re.IGNORECASE)
        else:
            parts = [question]
        
        # First part has the positive ingredient
        positive_ingredient = _find_ingredient(parts[0])
        if positive_ingredient:
            slots["ingredient"] = positive_ingredient
        
        # Second part (if exists) has the negative ingredient
        if len(parts) > 1:
            negative_ingredient = _find_ingredient(parts[1])
            if negative_ingredient:
                slots["exclude_ingredient"] = negative_ingredient
    
    elif shape == ShapeId.Q15:  # OPTIONAL MATCH on technique
        technique = _find_technique(question)
        if technique:
            slots["technique"] = technique
    
    return slots
