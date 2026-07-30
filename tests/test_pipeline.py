"""
test_pipeline.py
Basic checks for the resume analyzer pipeline. Run with:
    python -m pytest tests/test_pipeline.py -v
or simply:
    python tests/test_pipeline.py
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from resume_parser import extract_resume_text_from_path
from skill_extractor import load_skill_dictionary, extract_skills, skills_as_set
from job_matcher import load_job_roles, match_resume_to_roles
from roadmap_generator import analyze_skill_gap, generate_roadmap
from text_cleaner import clean_text

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample_resumes"


def test_clean_text_preserves_protected_terms():
    result = clean_text("Experienced in C++, C#, and .NET development!!!")
    assert "c++" in result
    assert "c#" in result
    assert ".net" in result


def test_extract_and_match_data_analyst_resume():
    skill_df = load_skill_dictionary()
    job_roles_df = load_job_roles()

    text = extract_resume_text_from_path(SAMPLE_DIR / "resume_data_analyst.docx")
    found = extract_skills(text, skill_df)
    found_set = skills_as_set(found)

    assert "python" in found_set
    assert "power bi" in found_set

    matches = match_resume_to_roles(text, job_roles_df)
    assert matches[0].role == "Data Analyst"


def test_skill_gap_and_roadmap_generation():
    gap = analyze_skill_gap(
        found_skills={"python", "pandas"},
        required_skills=["python", "pandas", "docker", "fastapi"],
    )
    assert gap.matched_skills == ["pandas", "python"]
    assert gap.missing_skills == ["docker", "fastapi"]

    roadmap = generate_roadmap(gap.missing_skills, weeks=4)
    assert len(roadmap) == 4


if __name__ == "__main__":
    test_clean_text_preserves_protected_terms()
    test_extract_and_match_data_analyst_resume()
    test_skill_gap_and_roadmap_generation()
    print("All tests passed.")
