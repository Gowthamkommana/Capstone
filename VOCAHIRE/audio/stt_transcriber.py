"""
audio/stt_transcriber.py

Speech-to-text via Deepgram nova-2.
Keywords auto-generated from user's resume — works for ANY user.
"""

import json
import re
import requests
from pathlib import Path
from config import DEEPGRAM_API_KEY

_DEEPGRAM_URL = "https://api.deepgram.com/v1/listen"

_BASE_PARAMS = {
    "model":           "nova-2",
    "language":        "en-IN",
    "filler_words":    "false",
    "numerals":        "true",
    "punctuate":       "true",
    "smart_format":    "true",
    "detect_language": "false",
}

# Generic tech keywords — safe for all users
_GENERIC_KEYWORDS = [
    "IIT:3", "NIT:3", "BITS:3", "VIT:3", "SRM:3",
    "B.Tech:2", "M.Tech:2", "MBA:2",
    "Python:2", "Java:2", "JavaScript:2",
    "Flask:2", "Django:2", "React:2", "Node:2",
    "MySQL:2", "MongoDB:2", "PostgreSQL:2",
    "GitHub:2", "Docker:2",
    "machine learning:2", "deep learning:2",
    "data science:2", "artificial intelligence:2",
    "neural network:2", "transformer:2",
    "Hugging Face:2", "TensorFlow:2", "PyTorch:2",
]

# Common Indian cities boosted high so Deepgram picks them
# over similar-sounding English words (e.g. Patna → partner)
_CITY_KEYWORDS = [
    "Patna:5", "Mumbai:4", "Delhi:4", "Chennai:4", "Kolkata:4",
    "Bangalore:4", "Hyderabad:4", "Pune:4", "Ahmedabad:4",
    "Jaipur:4", "Lucknow:4", "Kanpur:4", "Nagpur:4",
    "Visakhapatnam:5", "Bhopal:4", "Indore:4",
    "Kochi:4", "Guwahati:4", "Chandigarh:4", "Surat:4",
    "Warangal:4", "Tirumala:4", "Bobbili:4", "Guntur:4",
    "Vellore:4", "Manipal:4", "Pilani:4",
]


def _keywords_from_resume(parsed_resume_path: str) -> list[str]:
    """
    Read this user's parsed_resume.json and extract:
    - Their name, college, city  → boosted at :5
    - Skills, tools              → boosted at :2
    - Project keywords           → boosted at :3
    Works for ANY user automatically — zero hardcoding.
    """
    path = Path(parsed_resume_path)
    if not path.exists():
        return []

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return []

    keywords: dict[str, int] = {}

    all_text = " ".join(
        data.get("education", []) +
        data.get("skills", []) +
        data.get("projects", [])
    )

    # Skip these common words that get falsely extracted
    _SKIP = {
        "the", "and", "for", "with", "from", "using", "based",
        "this", "that", "each", "into", "also", "more", "only",
        "major", "data", "model", "used", "built", "created",
        "marks", "present", "college", "school", "institute",
    }

    # Capitalized single words → likely names, places, tools
    for word in re.findall(r'\b[A-Z][a-zA-Z]{2,}\b', all_text):
        if word.lower() not in _SKIP:
            boost = 5 if len(word) <= 9 else 3
            keywords[word] = max(keywords.get(word, 0), boost)

    # Multi-word proper nouns → "IIT Patna", "Hugging Face", etc.
    for phrase in re.findall(r'[A-Z][a-zA-Z]+(?:\s[A-Z][a-zA-Z]+)+', all_text):
        keywords[phrase] = 4

    # Lowercase skill names
    _SKILL_MAP = {
        "python": "Python", "flask": "Flask", "django": "Django",
        "react": "React", "numpy": "NumPy", "pandas": "Pandas",
        "pytorch": "PyTorch", "tensorflow": "TensorFlow",
        "mysql": "MySQL", "mongodb": "MongoDB", "github": "GitHub",
        "docker": "Docker", "opencv": "OpenCV", "sklearn": "Sklearn",
        "javascript": "JavaScript", "typescript": "TypeScript",
    }
    for lower, proper in _SKILL_MAP.items():
        if lower in all_text.lower():
            keywords[proper] = 2

    return [f"{w}:{b}" for w, b in keywords.items()][:50]


def transcribe_audio(audio_path: str, parsed_resume_path: str = "") -> str:
    """
    Transcribe a .wav file using Deepgram nova-2 (Indian English).

    Args:
        audio_path:          Path to the recorded .wav file.
        parsed_resume_path:  Path to this user's parsed_resume.json (optional).

    Returns:
        Transcribed text string, or empty string on failure.
    """
    print(f"🧠 Transcribing: {audio_path}")

    # Combine all keyword lists
    keywords = _GENERIC_KEYWORDS + _CITY_KEYWORDS
    if parsed_resume_path:
        resume_kw = _keywords_from_resume(parsed_resume_path)
        keywords.extend(resume_kw)
        print(f"🔑 {len(resume_kw)} resume keywords boosted")

    keywords = list(dict.fromkeys(keywords))[:200]  # deduplicate, max 200

    params = {**_BASE_PARAMS, "keywords": keywords}

    try:
        with open(audio_path, "rb") as f:
            audio_data = f.read()

        response = requests.post(
            _DEEPGRAM_URL,
            headers={
                "Authorization": f"Token {DEEPGRAM_API_KEY}",
                "Content-Type": "audio/wav",
            },
            params=params,
            data=audio_data,
            timeout=30,
        )
        response.raise_for_status()
        result = response.json()

        transcript = (
            result["results"]["channels"][0]["alternatives"][0]["transcript"]
        )
        return transcript.strip()

    except requests.HTTPError as exc:
        print(f"⚠️ Deepgram HTTP error {exc.response.status_code}: {exc.response.text}")
        return ""
    except KeyError:
        print("⚠️ Unexpected Deepgram response format.")
        return ""
    except Exception as exc:
        print(f"⚠️ Transcription error: {exc}")
        return ""
