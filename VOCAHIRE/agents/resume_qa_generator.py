"""
agents/resume_qa_generator.py

Generates a technical interview question based on the candidate's parsed resume
using Groq (LLaMA 3).
"""

import json
from pathlib import Path
from groq import Groq

from config import GROQ_API_KEY, MODEL_NAME

# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)

_SYSTEM_PROMPT = "You are a helpful AI interview assistant."

_FALLBACK = "Tell me about a project you worked on."


def generate_resume_question(parsed_resume_path: str) -> str | None:
    """
    Generate one technical interview question from the candidate's resume.

    Args:
        parsed_resume_path: Path to the user's parsed_resume.json file.

    Returns:
        A question string, or None if the resume could not be loaded.
    """
    path = Path(parsed_resume_path)

    if not path.exists():
        print(f"⚠️ parsed_resume.json not found at {path}")
        return None

    try:
        with open(path, "r", encoding="utf-8") as f:
            resume_data = json.load(f)
    except Exception as exc:
        print(f"⚠️ Error reading resume: {exc}")
        return None

    # Combine resume sections
    resume_str = "\n".join(
        resume_data.get("projects", [])
        + resume_data.get("skills", [])
        + resume_data.get("education", [])
    )

    prompt = (
        "You are an intelligent interview assistant.\n\n"
        "Based on the resume content below, generate one technical interview question "
        "that could be asked to the candidate.\n\n"
        f"Resume:\n{resume_str}\n\n"
        "ONLY return the interview question, no explanation, no intro, no quotes."
    )

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            max_tokens=120,
        )

        return response.choices[0].message.content.strip()

    except Exception as exc:
        print(f"⚠️ resume_qa_generator error: {exc}")
        return _FALLBACK