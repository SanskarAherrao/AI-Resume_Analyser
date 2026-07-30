"""
job_matcher.py
Compares resume text against job-role requirements using TF-IDF
vectors and cosine similarity (the "beginner approach" from the
project guidance), and ranks roles from highest to lowest match.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from text_cleaner import normalize_for_matching

DEFAULT_JOB_ROLES_PATH = Path(__file__).parent / "data" / "job_roles.csv"


@dataclass
class RoleMatch:
    role: str
    score_percent: float
    required_skills: list[str]


def load_job_roles(path: Path = DEFAULT_JOB_ROLES_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["required_skills"] = df["required_skills"].apply(
        lambda cell: [skill.strip().lower() for skill in str(cell).split(";") if skill.strip()]
    )
    return df


def match_resume_to_roles(resume_text: str, job_roles_df: pd.DataFrame | None = None) -> list[RoleMatch]:
    """
    Convert the resume and every job role's skill list into TF-IDF
    vectors, calculate cosine similarity, and rank roles from
    highest to lowest score.
    """
    if job_roles_df is None:
        job_roles_df = load_job_roles()

    resume_doc = normalize_for_matching(resume_text)
    role_docs = [" ".join(skills) for skills in job_roles_df["required_skills"]]

    corpus = [resume_doc] + role_docs
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(corpus)

    resume_vector = tfidf_matrix[0:1]
    role_vectors = tfidf_matrix[1:]
    similarities = cosine_similarity(resume_vector, role_vectors)[0]

    matches = [
        RoleMatch(
            role=row["role"],
            score_percent=round(float(similarity) * 100, 1),
            required_skills=row["required_skills"],
        )
        for row, similarity in zip(job_roles_df.to_dict("records"), similarities)
    ]

    matches.sort(key=lambda match: match.score_percent, reverse=True)
    return matches


def top_n_roles(matches: list[RoleMatch], n: int = 3) -> list[RoleMatch]:
    return matches[:n]
