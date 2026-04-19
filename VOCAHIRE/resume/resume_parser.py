"""
resume/resume_parser.py

Extracts structured data (education, skills, projects) from a PDF resume
using PyMuPDF and saves it as parsed_resume.json.

The output path is always supplied by the caller — never hardcoded.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import fitz  # PyMuPDF


# ── Section detection ──────────────────────────────────────────────────────────

_EDUCATION_HEADERS = {"education", "academic background", "qualifications"}
_SKILLS_HEADERS = {"skill", "skills", "technical skills", "technologies"}
_PROJECT_HEADERS = {"project", "projects", "major projects", "personal projects"}
_STOP_HEADERS = {
    "experience", "work experience", "internship", "certification",
    "summary", "objective", "awards", "hobbies", "interests", "references",
}

_PROJECT_KEYWORDS = {
    "project", "developed", "built", "created", "implemented", "designed",
    "engineered", "simulated", "constructed", "launched", "assembled",
    "prototyped", "translated", "trained", "emulator", "translator", "game",
    "website", "reservation", "detector", "chatbot", "pipeline", "system",
    "analysis", "forecasting", "vision hub", "railway", "dashboard",
}


def _classify_header(line: str) -> str | None:
    """Return 'education' | 'skills' | 'projects' | 'stop' | None."""
    lower = line.lower()
    if any(h in lower for h in _EDUCATION_HEADERS):
        return "education"
    if any(h in lower for h in _SKILLS_HEADERS):
        return "skills"
    if any(h in lower for h in _PROJECT_HEADERS):
        return "projects"
    if any(h in lower for h in _STOP_HEADERS):
        return "stop"
    return None


# ── Text extraction ────────────────────────────────────────────────────────────

def extract_text(pdf_path: str | Path) -> str:
    """Return all text from a PDF, page by page."""
    doc = fitz.open(str(pdf_path))
    pages = [page.get_text() for page in doc]
    doc.close()
    return "\n".join(pages)


def extract_sections(text: str) -> dict[str, list[str]]:
    """Parse raw resume text into education / skills / projects lists."""
    lines = text.split("\n")

    education: list[str] = []
    skills: list[str] = []
    projects: list[str] = []

    current_section: str | None = None
    current_project = ""

    for raw_line in lines:
        clean = raw_line.strip()
        if not clean:
            continue

        header = _classify_header(clean)

        if header == "stop":
            # Flush any pending project, then leave all sections
            if current_project:
                projects.append(current_project.strip())
                current_project = ""
            current_section = None
            continue

        if header in ("education", "skills", "projects"):
            if current_project:
                projects.append(current_project.strip())
                current_project = ""
            current_section = header
            continue

        # ── Accumulate content ─────────────────────────────────────────────
        if current_section == "education":
            education.append(clean)

        elif current_section == "skills":
            skills.append(clean)

        elif current_section == "projects":
            lower = clean.lower()
            is_new_project = (
                any(k in lower for k in _PROJECT_KEYWORDS)
                and len(clean.split()) < 15
            ) or clean.endswith(":")

            if is_new_project:
                if current_project:
                    projects.append(current_project.strip())
                current_project = clean + " "
            else:
                current_project += clean + " "

    # Flush final project
    if current_project:
        projects.append(current_project.strip())

    return {"education": education, "skills": skills, "projects": projects}


# ── Public API ─────────────────────────────────────────────────────────────────

def parse_resume(pdf_path: str | Path, output_json_path: str | Path) -> dict:
    """
    Parse *pdf_path* and write the result to *output_json_path*.

    Args:
        pdf_path:         Path to the candidate's Resume.pdf.
        output_json_path: Where to save the parsed JSON (caller decides).

    Returns:
        The parsed data dict.
    """
    output_json_path = Path(output_json_path)
    output_json_path.parent.mkdir(parents=True, exist_ok=True)

    text = extract_text(pdf_path)
    parsed = extract_sections(text)

    with open(output_json_path, "w", encoding="utf-8") as f:
        json.dump(parsed, f, indent=2, ensure_ascii=False)

    print(f"✅ Resume parsed → {output_json_path}")
    return parsed
