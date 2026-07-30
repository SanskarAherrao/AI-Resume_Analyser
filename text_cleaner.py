"""
text_cleaner.py
Cleans and normalizes raw resume text while preserving technical
symbols such as C++, C#, and .NET so they are not destroyed by
generic punctuation stripping.
"""

from __future__ import annotations

import re

# Symbols that must survive cleaning because they are meaningful
# technical terms on their own (order matters: longer tokens first).
_PROTECTED_TERMS = ["c++", "c#", ".net", "node.js", "asp.net"]


def _protect_terms(text: str) -> tuple[str, dict[str, str]]:
    """Temporarily replace protected terms with safe placeholders."""
    placeholders: dict[str, str] = {}
    protected_text = text

    for index, term in enumerate(_PROTECTED_TERMS):
        placeholder = f"zzzprotectedterm{index}zzz"
        pattern = re.compile(re.escape(term), re.IGNORECASE)
        if pattern.search(protected_text):
            protected_text = pattern.sub(placeholder, protected_text)
            placeholders[placeholder] = term

    return protected_text, placeholders


def _restore_terms(text: str, placeholders: dict[str, str]) -> str:
    for placeholder, term in placeholders.items():
        text = text.replace(placeholder, term)
    return text


def clean_text(raw_text: str) -> str:
    """
    Lowercase, remove unnecessary symbols/repeated spaces, and keep
    important technical symbols intact.
    """
    if not raw_text:
        return ""

    text = raw_text.lower()
    text, placeholders = _protect_terms(text)

    # Remove bullet characters and stray punctuation but keep
    # letters, digits, whitespace, and a few useful separators.
    text = re.sub(r"[•●▪◦·]", " ", text)
    text = re.sub(r"[^a-z0-9\s._#+/-]", " ", text)

    # Collapse repeated whitespace into a single space.
    text = re.sub(r"\s+", " ", text).strip()

    text = _restore_terms(text, placeholders)
    return text


def normalize_for_matching(text: str) -> str:
    """A slightly looser normalization used before TF-IDF vectorizing."""
    text = clean_text(text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text
