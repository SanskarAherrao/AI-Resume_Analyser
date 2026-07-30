# AI Resume Analyzer and Job Recommendation System

An NLP-based Streamlit application that compares an uploaded resume
against a set of job roles, calculates a match score, highlights
missing skills, and generates a simple learning roadmap.

![Workflow](reports/architecture_diagram.png)

## Features

- Upload a resume in **PDF or DOCX** format.
- Extracts and cleans resume text (keeps technical terms like `C++`, `C#`, `.NET`).
- Detects 20+ job-related skills from a controlled skill dictionary, grouped by category.
- Compares the resume with **8 job roles** using **TF-IDF + cosine similarity**.
- Ranks roles from highest to lowest match and recommends the **top 3**.
- Shows a skill-gap analysis (matched vs. missing skills) for a chosen target role.
- Generates a rule-based **4-week learning roadmap** for missing skills.
- Streamlit dashboard with charts and a downloadable `.txt` analysis report.

## Project structure

```text
ai_resume_analyzer/
├── app.py                  # Streamlit dashboard (entry point)
├── resume_parser.py        # PDF/DOCX text extraction + validation
├── text_cleaner.py         # Text cleaning/normalization
├── skill_extractor.py      # Skill dictionary matching
├── job_matcher.py          # TF-IDF + cosine similarity matching
├── roadmap_generator.py    # Skill-gap analysis + roadmap
├── requirements.txt
├── README.md
├── .gitignore
├── data/
│   ├── job_roles.csv        # Job roles and required skills
│   └── skill_dictionary.csv # Controlled skill list with categories
├── sample_resumes/          # Sample DOCX resumes for quick testing
├── reports/                 # Generated diagrams / sample reports
└── tests/
    ├── test_cases.csv       # Manual test tracking sheet
    └── test_pipeline.py     # Automated checks (pytest or plain run)
```

## Setup (Windows / VS Code)

```powershell
cd ai_resume_analyzer
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Setup (macOS/Linux)

```bash
cd ai_resume_analyzer
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## Run the app

```bash
streamlit run app.py
```

Open the URL Streamlit prints (usually `http://localhost:8501`).

Then:
1. Upload one of the sample resumes from `sample_resumes/` (or your own PDF/DOCX).
2. Choose a target role from the sidebar.
3. Click **Analyze Resume**.
4. Review the match score, skill gap, roadmap, and top-3 recommended roles.
5. Download the `.txt` analysis report if needed.

## Run the tests

```bash
python -m pytest tests/test_pipeline.py -v
```

## How matching works (beginner approach)

1. Resume text and each job role's required-skills list are converted into TF-IDF vectors.
2. Cosine similarity is calculated between the resume vector and each role vector.
3. Roles are ranked by similarity score (shown as a percentage).
4. Skills found in the resume are compared against the target role's required
   skills to produce a matched/missing list, which feeds the roadmap generator.

## Extending the project (optional advanced ideas from the project guidance)

- Swap TF-IDF for **Sentence Transformers** embeddings for semantic matching.
- Add spaCy-based entity/section detection (education, projects, experience).
- Add an LLM-based feedback layer (Groq/Gemini/OpenAI) with a controlled prompt.
- Add a FastAPI backend, a database (SQLite/PostgreSQL), and Docker deployment.
- Allow uploading a custom job description instead of only predefined roles.

## Responsible AI notes

- This tool is for **guidance only**, not automatic hiring or rejection.
- It does not use gender, age, religion, nationality, photos, marital status, or disability.
- Match scores are estimates; a missing keyword does not always mean missing ability.
- Uploaded resumes are processed in memory for the session and are not stored permanently.
