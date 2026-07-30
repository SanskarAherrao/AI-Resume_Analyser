"""
roadmap_generator.py
Module 6 (Skill-Gap Analysis) + a rule-based learning roadmap
generator. Compares the skills found in a resume with a target
role's required skills and produces a simple week-by-week plan for
the missing ones.
"""

from __future__ import annotations

from dataclasses import dataclass

# A small set of suggested learning topics/resources per skill.
# Falls back to a generic "Learn the fundamentals of X" if not listed.
_LEARNING_TOPICS: dict[str, str] = {
    "docker": "Docker fundamentals: images, containers, and Dockerfiles",
    "fastapi": "Build and deploy a simple REST API with FastAPI",
    "mlflow": "Experiment tracking and model registry with MLflow",
    "cloud deployment": "Deploying an app to a cloud platform (Streamlit Cloud/Render/AWS)",
    "aws": "AWS fundamentals: S3, EC2, and IAM basics",
    "azure": "Azure fundamentals and core services",
    "gcp": "Google Cloud fundamentals and core services",
    "kubernetes": "Container orchestration basics with Kubernetes",
    "sql": "SQL joins, aggregations, and query writing practice",
    "power bi": "Building interactive dashboards in Power BI",
    "scikit-learn": "Classification/regression pipelines with scikit-learn",
    "machine learning": "Core ML concepts: train/test split, overfitting, evaluation metrics",
    "deep learning": "Neural network fundamentals (forward/backward pass, layers)",
    "nlp": "Text preprocessing, tokenization, and embeddings for NLP",
    "transformers": "Using the Hugging Face Transformers library",
    "hugging face": "Fine-tuning and using pretrained models from Hugging Face",
    "opencv": "Image processing basics with OpenCV",
    "cnn": "Convolutional Neural Networks for image tasks",
    "yolo": "Object detection with YOLO models",
    "llm": "Working with large language models and prompting",
    "rag": "Building a Retrieval-Augmented Generation pipeline",
    "prompt engineering": "Writing effective, structured prompts for LLMs",
    "git": "Version control basics: commits, branches, and pull requests",
    "rest api": "Designing and consuming REST APIs",
}


@dataclass
class SkillGap:
    matched_skills: list[str]
    missing_skills: list[str]


def analyze_skill_gap(found_skills: set[str], required_skills: list[str]) -> SkillGap:
    required_set = {skill.lower() for skill in required_skills}
    matched = sorted(required_set & found_skills)
    missing = sorted(required_set - found_skills)
    return SkillGap(matched_skills=matched, missing_skills=missing)


def _topic_for(skill: str) -> str:
    return _LEARNING_TOPICS.get(skill, f"Learn the fundamentals of {skill}")


def generate_roadmap(missing_skills: list[str], weeks: int = 4) -> list[str]:
    """
    Produce a simple week-by-week roadmap covering the missing
    skills. If there are more skills than weeks, multiple skills are
    grouped into the same week; if there are fewer, remaining weeks
    are used for practice/projects.
    """
    if not missing_skills:
        return ["No major skill gaps found for this role. Focus on building a portfolio project."]

    roadmap = []
    skills_per_week = max(1, -(-len(missing_skills) // weeks))  # ceiling division

    for week_index in range(weeks):
        start = week_index * skills_per_week
        week_skills = missing_skills[start:start + skills_per_week]
        if not week_skills:
            roadmap.append(f"Week {week_index + 1}: Build a small project applying everything learned so far")
            continue
        topics = "; ".join(_topic_for(skill) for skill in week_skills)
        roadmap.append(f"Week {week_index + 1}: {topics}")

    return roadmap
