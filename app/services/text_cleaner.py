import re
import string


def clean_text(text: str) -> str:
    """
    Clean and normalize input text for processing.
    """
    # Lowercase
    text = text.lower()

    # Remove URLs
    text = re.sub(r'http\S+|www\.\S+', '', text)

    # Remove email addresses
    text = re.sub(r'\S+@\S+', '', text)

    # Remove special characters but keep spaces and hyphens between words
    text = re.sub(r'[^\w\s\-\+\#\.]', ' ', text)

    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text).strip()

    return text


def tokenize(text: str) -> list:
    """
    Simple tokenizer that splits on whitespace and punctuation.
    """
    text = clean_text(text)
    tokens = text.split()
    return tokens


def get_ngrams(text: str, n: int = 2) -> list:
    """
    Returns n-grams from text (useful for multi-word skills like 'machine learning').
    """
    tokens = clean_text(text).split()
    ngrams = []
    for i in range(len(tokens) - n + 1):
        ngram = ' '.join(tokens[i:i + n])
        ngrams.append(ngram)
    return ngrams