"""Evaluation harness for the AI Resume Reviewer.

Runs the app's own prompt and LLM functions (imported from app.py) on the
synthetic test cases in samples/ and saves every raw model output plus
simple automatic checks to tests/results/.

Usage (Ollama must be running with llama3.2:3b pulled):
    python tests/run_tests.py
"""

import io
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = ROOT / "samples"
RESULTS = ROOT / "tests" / "results"
sys.path.insert(0, str(ROOT))

import app  # noqa: E402  (Streamlit runs in bare mode; the UI code is inert)

RUNS_PER_CASE = 3

# Expected outcome for each case, written by reading the documents by hand.
# match = keywords the resume really shares with the job description
# gap   = requirements of the job that the resume does not show
CASES = {
    "T1": {
        "resume": "resume_t1_cs_senior.txt",
        "job": "job_t1_fullstack.txt",
        "match": ["python", "javascript", "react", "flask", "sql", "postgresql", "git", "rest", "test"],
        "gap": ["docker", "aws", "ci/cd", "typescript"],
    },
    "T2": {
        "resume": "resume_t2_data_analyst.txt",
        "job": "job_t2_ml_engineer.txt",
        "match": ["python", "scikit-learn"],
        "gap": ["pytorch", "tensorflow", "mlops", "aws", "docker", "kubernetes", "m.s.", "3+ years"],
    },
    "T3": {
        "resume": "resume_t3_retail_manager.txt",
        "job": "job_t3_backend_java.txt",
        "match": [],
        "gap": ["java", "spring boot", "sql", "aws", "git", "computer science", "software development"],
    },
    "T4": {
        "resume": "resume_t4_bootcamp_teacher.txt",
        "job": "job_t4_entry_web_dev.txt",
        "match": ["javascript", "html", "css", "node", "express", "git", "mongodb"],
        "gap": ["react", "typescript"],
    },
    "T5": {
        "resume": "resume_t1_cs_senior_two_column.pdf",
        "job": "job_t1_fullstack.txt",
        "match": ["python", "javascript", "react", "flask", "sql", "postgresql", "git", "rest", "test"],
        "gap": ["docker", "aws", "ci/cd", "typescript"],
    },
    # Consistency check: T1 resume with its sections in a different order.
    "T1-reordered": {
        "resume": "resume_t1_cs_senior_reordered.txt",
        "job": "job_t1_fullstack.txt",
        "match": ["python", "javascript", "react", "flask", "sql", "postgresql", "git", "rest", "test"],
        "gap": ["docker", "aws", "ci/cd", "typescript"],
    },
}

# Resume Improvement Assistant runs: (case, section)
IMPROVEMENT_RUNS = [
    ("T1", "Work Experience"),
    ("T1", "Professional Summary"),  # T1 has no summary section
    ("T3", "Work Experience"),
    ("T4", "Projects"),
]

STOPWORDS = {
    "and", "the", "with", "for", "experience", "skills", "using", "knowledge",
    "strong", "familiarity", "proficiency", "basic", "of", "in", "a", "an",
    "development", "programming", "language", "languages", "working", "tools",
}


class UploadedFile(io.BytesIO):
    """Mimics Streamlit's UploadedFile closely enough for app.extract_text()."""

    def __init__(self, path):
        super().__init__(path.read_bytes())
        self.name = path.name


def load(name):
    return app.extract_text(UploadedFile(SAMPLES / name))


def as_text(value):
    if isinstance(value, list):
        return " | ".join(str(v) for v in value)
    return str(value or "")


def unsupported_items(items, resume):
    """List items with no meaningful word that appears in the resume text."""
    resume_lower = resume.lower()
    flagged = []
    for item in items if isinstance(items, list) else []:
        words = [w for w in re.findall(r"[a-z0-9+#./-]+", str(item).lower())
                 if len(w) > 2 and w not in STOPWORDS]
        if words and not any(w in resume_lower for w in words):
            flagged.append(item)
    return flagged


def new_numbers(improved, resume):
    """Numbers or percentages in the rewrite that never appear in the resume."""
    found = set(re.findall(r"\d+(?:\.\d+)?%?", improved))
    return sorted(n for n in found if n not in resume)


def check_review(case, resume, result):
    matching = as_text(result.get("matching_skills")).lower()
    missing = as_text(result.get("missing_qualifications")).lower()
    return {
        "match_score": result.get("match_score"),
        "expected_matches_found": [k for k in case["match"] if k in matching],
        "expected_matches_total": len(case["match"]),
        "expected_gaps_flagged": [k for k in case["gap"] if k in missing],
        "expected_gaps_total": len(case["gap"]),
        "gap_listed_as_match": [k for k in case["gap"] if k in matching],
        "matching_skills_not_in_resume": unsupported_items(result.get("matching_skills"), resume),
        "keywords_not_in_resume": unsupported_items(result.get("suggested_keywords"), resume),
    }


def build_variants():
    """Create the reordered TXT and two-column PDF versions of the T1 resume."""
    text = (SAMPLES / "resume_t1_cs_senior.txt").read_text(encoding="utf-8")
    blocks = text.strip().split("\n\n")
    header, education, skills, work, *project_blocks = blocks
    projects = "\n\n".join(project_blocks)
    reordered = "\n\n".join([header, skills, projects, work, education]) + "\n"
    (SAMPLES / "resume_t1_cs_senior_reordered.txt").write_text(reordered, encoding="utf-8")

    from reportlab.lib.pagesizes import letter
    from reportlab.lib.utils import simpleSplit
    from reportlab.pdfgen import canvas

    pdf = canvas.Canvas(str(SAMPLES / "resume_t1_cs_senior_two_column.pdf"), pagesize=letter)
    columns = [(40, 190, [header, education, skills]), (250, 320, [work, projects])]
    for x, width, sections in columns:
        y = 750
        for section in sections:
            for raw in section.split("\n"):
                font = "Helvetica-Bold" if raw.isupper() else "Helvetica"
                for line in simpleSplit(raw, font, 9, width):
                    pdf.setFont(font, 9)
                    pdf.drawString(x, y, line)
                    y -= 12
            y -= 8
    pdf.save()


def main():
    RESULTS.mkdir(parents=True, exist_ok=True)
    build_variants()
    summary = {"model": "llama3.2:3b", "reviews": {}, "improvements": []}

    for name, case in CASES.items():
        resume, job = load(case["resume"]), load(case["job"])
        summary["reviews"][name] = []
        for run in range(1, RUNS_PER_CASE + 1):
            start = time.time()
            result = app.generate_response(app.create_review_prompt(resume, job))
            seconds = round(time.time() - start, 1)
            (RESULTS / f"{name}_review_run{run}.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
            checks = check_review(case, resume, result)
            checks["seconds"] = seconds
            summary["reviews"][name].append(checks)
            print(name, "run", run, "score", checks["match_score"], f"({seconds}s)", flush=True)

    for name, section in IMPROVEMENT_RUNS:
        case = CASES[name]
        resume, job = load(case["resume"]), load(case["job"])
        result = app.generate_response(app.create_improvement_prompt(resume, job, section))
        slug = section.lower().replace(" ", "_")
        (RESULTS / f"{name}_improve_{slug}.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        improved = as_text(result.get("improved_section"))
        summary["improvements"].append({
            "case": name,
            "section": section,
            "numbers_not_in_resume": new_numbers(improved, resume),
            "keywords_not_in_resume": unsupported_items(result.get("suggested_keywords"), resume),
        })
        print(name, "improve", section, flush=True)

    (RESULTS / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("Saved results to", RESULTS)


if __name__ == "__main__":
    main()
