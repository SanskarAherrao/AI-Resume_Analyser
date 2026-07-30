"""
app.py
Streamlit dashboard for the AI Resume Analyzer and Job
Recommendation System. Ties together resume parsing, cleaning,
skill extraction, job matching, and roadmap generation.
"""

from __future__ import annotations

from datetime import datetime

import pandas as pd
import streamlit as st

from resume_parser import extract_resume_text, UnsupportedFileError
from skill_extractor import (
    load_skill_dictionary,
    extract_skills,
    group_skills_by_category,
    skills_as_set,
)
from job_matcher import load_job_roles, match_resume_to_roles, top_n_roles
from roadmap_generator import analyze_skill_gap, generate_roadmap

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")

# ---------------------------------------------------------------------
# Cached resources (loaded once per session)
# ---------------------------------------------------------------------
@st.cache_data
def get_skill_dictionary():
    return load_skill_dictionary()


@st.cache_data
def get_job_roles():
    return load_job_roles()


skill_df = get_skill_dictionary()
job_roles_df = get_job_roles()

# ---------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------
st.title("📄 AI Resume Analyzer & Job Recommendation System")
st.caption(
    "Upload a resume to see a match score, missing skills, and a simple "
    "learning roadmap for your target role."
)

with st.expander("ℹ️ Responsible use notes", expanded=False):
    st.markdown(
        "- This tool is for **guidance only** — it does not make hiring decisions.\n"
        "- It evaluates only job-related **skills, education, projects, and experience**. "
        "It does not use gender, age, religion, nationality, photos, marital status, or disability.\n"
        "- Match scores are **estimates**, not guarantees. A missing keyword does not always mean missing ability.\n"
        "- Uploaded resumes are processed **in memory only** for this session and are not stored permanently."
    )

# ---------------------------------------------------------------------
# Sidebar - upload and role selection
# ---------------------------------------------------------------------
st.sidebar.header("1. Upload your resume")
uploaded_file = st.sidebar.file_uploader("PDF or DOCX, max 5 MB", type=["pdf", "docx"])

st.sidebar.header("2. Choose a target role")
target_role = st.sidebar.selectbox("Target role", job_roles_df["role"].tolist())

analyze_clicked = st.sidebar.button("Analyze Resume", type="primary", use_container_width=True)

# ---------------------------------------------------------------------
# Main analysis
# ---------------------------------------------------------------------
if analyze_clicked:
    if uploaded_file is None:
        st.warning("Please upload a PDF or DOCX resume first.")
        st.stop()

    try:
        file_bytes = uploaded_file.getvalue()
        raw_text = extract_resume_text(uploaded_file.name, file_bytes)
    except UnsupportedFileError as error:
        st.error(str(error))
        st.stop()
    except ValueError as error:
        st.error(str(error))
        st.stop()

    st.success(f"Loaded **{uploaded_file.name}** ({len(file_bytes) / 1024:.1f} KB)")

    # ---- Module 3: Skill extraction ----
    found_skills = extract_skills(raw_text, skill_df)
    grouped_skills = group_skills_by_category(found_skills)
    found_skill_set = skills_as_set(found_skills)

    # ---- Module 5: Matching and recommendation ----
    all_matches = match_resume_to_roles(raw_text, job_roles_df)
    top_matches = top_n_roles(all_matches, n=3)

    target_match = next(m for m in all_matches if m.role == target_role)

    # ---- Module 6: Skill-gap analysis ----
    gap = analyze_skill_gap(found_skill_set, target_match.required_skills)
    roadmap = generate_roadmap(gap.missing_skills)

    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.subheader(f"🎯 Target Role: {target_role}")
        st.metric("Match Score", f"{target_match.score_percent:.0f}%")

        st.markdown("**✅ Skills Found in Resume (for this role)**")
        if gap.matched_skills:
            st.write(", ".join(sorted(gap.matched_skills)))
        else:
            st.write("_None of the target role's required skills were detected._")

        st.markdown("**⚠️ Missing Skills (for this role)**")
        if gap.missing_skills:
            st.write(", ".join(sorted(gap.missing_skills)))
        else:
            st.write("_No missing skills detected — great match!_")

        st.markdown("**🗺️ Suggested 4-Week Learning Roadmap**")
        for line in roadmap:
            st.write(f"- {line}")

    with col_right:
        st.subheader("📊 Recommended Roles (Top 3)")
        top_df = pd.DataFrame(
            {"Role": [m.role for m in top_matches], "Match %": [m.score_percent for m in top_matches]}
        ).set_index("Role")
        st.bar_chart(top_df)

        st.markdown("**Full ranking across all roles**")
        full_df = pd.DataFrame(
            {"Role": [m.role for m in all_matches], "Match %": [m.score_percent for m in all_matches]}
        )
        st.dataframe(full_df, use_container_width=True, hide_index=True)

        st.subheader("🧩 All Extracted Skills (by category)")
        if grouped_skills:
            for category, skills in sorted(grouped_skills.items()):
                st.write(f"**{category}:** {', '.join(sorted(skills))}")
        else:
            st.write("_No known skills were detected in this resume._")

    # ---- Downloadable report ----
    st.divider()
    report_lines = [
        "AI RESUME ANALYZER - ANALYSIS REPORT",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"Resume file: {uploaded_file.name}",
        "",
        f"Target Role: {target_role}",
        f"Match Score: {target_match.score_percent:.0f}%",
        "",
       "Skills Found:",
       *([f"- {s}" for s in sorted(gap.matched_skills)] if gap.matched_skills else ["- None"]),
       "",
       "Missing Skills:",
        *([f"- {s}" for s in sorted(gap.missing_skills)] if gap.missing_skills else ["- None"]),
        "",
        "Recommended Roles:",
        *[f"{i+1}. {m.role} - {m.score_percent:.0f}%" for i, m in enumerate(top_matches)],
        "",
        "Suggested Roadmap:",
        *roadmap,
        "",
        "Note: Match scores are estimates for guidance only and do not represent",
        "a hiring decision. Missing keywords do not always mean missing ability.",
    ]
    report_text = "\n".join(report_lines)

    st.download_button(
        "⬇️ Download Analysis Report (.txt)",
        data=report_text,
        file_name=f"resume_analysis_{uploaded_file.name.rsplit('.', 1)[0]}.txt",
        mime="text/plain",
    )

else:
    st.info("Upload a resume and click **Analyze Resume** in the sidebar to get started.")
