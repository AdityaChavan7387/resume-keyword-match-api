import re
from collections import Counter
from app.services.text_cleaner import clean_text

# Common English stopwords to filter out
STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for", "of",
    "with", "by", "from", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could", "should",
    "may", "might", "shall", "can", "need", "dare", "ought", "used", "not",
    "this", "that", "these", "those", "it", "its", "we", "our", "you", "your",
    "he", "she", "they", "their", "my", "i", "me", "him", "her", "us", "them",
    "what", "which", "who", "whom", "how", "when", "where", "why",
    "all", "each", "every", "both", "few", "more", "most", "other", "some", "such",
    "no", "nor", "so", "yet", "both", "either", "neither", "once", "than",
    "too", "very", "just", "as", "if", "then", "because", "while", "although",
    "looking", "seeking", "candidate", "required", "requirements", "must", "also",
    "ability", "strong", "good", "excellent", "including", "related", "relevant",
    "work", "working", "experience", "years", "role", "position", "job", "team",
    "company", "well", "new", "use", "using", "build", "building", "develop"
}

MIN_WORD_LENGTH = 3


def extract_keywords(text: str, top_n: int = 20) -> dict:
    """
    Extract important keywords from text with frequency count.
    Filters out stopwords and short words.
    """
    cleaned = clean_text(text)
    words = cleaned.split()

    # Filter words
    filtered = [
        w for w in words
        if w not in STOPWORDS
        and len(w) >= MIN_WORD_LENGTH
        and not w.isdigit()
    ]

    # Count frequency
    freq = Counter(filtered)
    top_keywords = [word for word, count in freq.most_common(top_n)]

    return {
        "keywords": top_keywords,
        "frequency": dict(freq.most_common(top_n))
    }