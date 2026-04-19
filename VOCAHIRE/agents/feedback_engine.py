"""
agents/feedback_engine.py

Generates short, constructive interview feedback using Groq (LLaMA 3).
"""

import re
from groq import Groq
from config import GROQ_API_KEY, MODEL_NAME

# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)

_SYSTEM_PROMPT = (
    "You are an AI interview coach speaking DIRECTLY to the candidate. "
    "Always use 'You' and 'Your' — never 'They' or 'Their'. "
    "Give direct, concise, kind feedback in plain sentences. "
    "Never use preamble, labels, or quotation marks. "
    "Always start directly with the feedback itself."
)

_FALLBACK = "Try to answer more clearly and confidently. Add a specific example to improve your response."


def _clean_feedback(text: str) -> str:
    """Strip preamble lines and surrounding quotes the model sometimes adds."""
    preamble_pattern = re.compile(
        r"^(here'?s?\b.*?:|feedback:|sure[,!]?|of course[,!]?|absolutely[,!]?"
        r"|great[,!]?|certainly[,!]?|no problem[,!]?)",
        re.IGNORECASE,
    )
    lines = text.strip().splitlines()
    cleaned = [l for l in lines if not preamble_pattern.match(l.strip())]
    result = " ".join(cleaned).strip().strip('"').strip("'").strip()
    return result


def generate_feedback(question: str, answer: str, hesitation_score: float) -> str:
    """
    Generate 2-3 sentence feedback for a candidate's answer.

    Args:
        question: The interview question that was asked.
        answer: The candidate's transcribed answer.
        hesitation_score: Percentage of silence detected (0-100).

    Returns:
        A clean feedback string with no preamble or surrounding quotes.
    """
    user_prompt = (
        f"Question asked: {question}\n"
        f"Candidate's answer: {answer}\n"
        f"Hesitation score: {hesitation_score}% (higher = more silence/pausing)\n\n"
        "Write exactly 2-3 sentences of coaching feedback covering:\n"
        "- How well they answered the question\n"
        "- Their confidence level based on the hesitation score\n"
        "- One specific improvement tip\n\n"
        "STRICT RULES:\n"
        "- Do NOT start with 'Here is...', 'Here's...', 'Feedback:', 'Sure!' or any preamble\n"
        "- Do NOT wrap your response in quotation marks\n"
        "- Start DIRECTLY with the first feedback sentence"
    )

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.7,
            max_tokens=150,
        )
        raw = response.choices[0].message.content.strip()
        return _clean_feedback(raw)

    except Exception as exc:
        print(f"⚠️ feedback_engine error: {exc}")
        return _FALLBACK
