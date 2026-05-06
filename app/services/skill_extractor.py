import json
import os
from rapidfuzz import fuzz
from app.services.text_cleaner import clean_text, get_ngrams

SKILLS_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'skills.json')

with open(SKILLS_PATH, 'r') as f:
    SKILLS_DATA = json.load(f)

ALL_TECHNICAL_SKILLS = [s.lower() for s in SKILLS_DATA["technical_skills"]]
ALL_SOFT_SKILLS = [s.lower() for s in SKILLS_DATA["soft_skills"]]
ALL_SKILLS = ALL_TECHNICAL_SKILLS + ALL_SOFT_SKILLS

# O(1) exact match lookup sets
TECHNICAL_SET = set(ALL_TECHNICAL_SKILLS)
SOFT_SET = set(ALL_SOFT_SKILLS)
ALL_SKILLS_SET = set(ALL_SKILLS)

FUZZY_THRESHOLD = 85
SKILLS_DB_VERSION = SKILLS_DATA.get("version", "1.0.0")


def extract_skills(text: str) -> dict:
    """
    Extract skills using O(1) set lookup first, fuzzy fallback only for misses.
    Much faster than pure fuzzy on every token.
    """
    cleaned = clean_text(text)
    words = cleaned.split()
    unigrams = words
    bigrams = get_ngrams(cleaned, 2)
    trigrams = get_ngrams(cleaned, 3)

    all_candidates = set(unigrams + bigrams + trigrams)

    found_technical = set()
    found_soft = set()

    # Pass 1: O(1) exact match
    exact_technical = all_candidates.intersection(TECHNICAL_SET)
    exact_soft = all_candidates.intersection(SOFT_SET)
    found_technical.update(exact_technical)
    found_soft.update(exact_soft)

    # Pass 2: Fuzzy match only for candidates that didn't exact-match
    already_matched = found_technical | found_soft
    remaining = all_candidates - already_matched

    for candidate in remaining:
        if len(candidate) < 2:
            continue

        for skill in ALL_TECHNICAL_SKILLS:
            score = fuzz.ratio(candidate, skill)
            if score >= FUZZY_THRESHOLD:
                found_technical.add(skill)
                break

        for skill in ALL_SOFT_SKILLS:
            score = fuzz.ratio(candidate, skill)
            if score >= FUZZY_THRESHOLD:
                found_soft.add(skill)
                break

    return {
        "technical": sorted(list(found_technical)),
        "soft": sorted(list(found_soft)),
        "all": sorted(list(found_technical | found_soft))
    }