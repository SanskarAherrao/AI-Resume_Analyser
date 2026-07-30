"""
skill_extractor.py
Loads a controlled skill dictionary and searches cleaned resume text
for those skills, grouping matches by category. Uses simple, explainable
keyword/phrase matching so results are easy to justify in a viva.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from text_cleaner import clean_text

DEFAULT_SKILL_DICTIONARY_PATH = Path(__file__).parent / "data" / "skill_dictionary.csv"


@dataclass
class SkillMatch:
    skill: str
    category: str


def load_skill_dictionary(path: Path = DEFAULT_SKILL_DICTIONARY_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["skill"] = df["skill"].str.strip().str.lower()
    df["category"] = df["category"].str.strip().str.title()
    return df


def _build_skill_pattern(skill: str) -> re.Pattern:
    """
    Build a regex that matches a skill as a whole phrase, tolerant of
    special characters like '++', '#', and '.' which \\b word
    boundaries do not handle well.
    """
    escaped = re.escape(skill)
    return re.compile(rf"(?<![a-z0-9]){escaped}(?![a-z0-9])", re.IGNORECASE)


def extract_skills(resume_text: str, skill_df: pd.DataFrame | None = None) -> list[SkillMatch]:
    """
    Search cleaned resume text for every skill in the dictionary.
    Returns one SkillMatch per skill found (no duplicates).
    """
    if skill_df is None:
        skill_df = load_skill_dictionary()

    cleaned = clean_text(resume_text)
    found: list[SkillMatch] = []

    for _, row in skill_df.iterrows():
        pattern = _build_skill_pattern(row["skill"])
        if pattern.search(cleaned):
            found.append(SkillMatch(skill=row["skill"], category=row["category"]))

    return found


def group_skills_by_category(skills: list[SkillMatch]) -> dict[str, list[str]]:
    grouped: dict[str, list[str]] = {}
    for match in skills:
        grouped.setdefault(match.category, []).append(match.skill)
    return grouped


def skills_as_set(skills: list[SkillMatch]) -> set[str]:
    return {match.skill for match in skills}
