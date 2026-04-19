"""
agents/fallback_qa_generator.py

Generates a generic HR/technical interview question as a fallback
when resume-based questions are exhausted, using Groq (LLaMA 3).
"""

from groq import Groq
from config import GROQ_API_KEY, MODEL_NAME

# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)

_SYSTEM_PROMPT = (
    "You are a professional HR interviewer. "
    "Generate short, helpful technical or behavioral interview questions."
)

_USER_PROMPT = (
    "Give a short, clear HR-style interview question.\n"
    "Don't include explanations or context—just the question itself."
)

_FALLBACK = "Tell me about a challenge you faced and how you handled it."


def generate_fallback_question() -> str:
    """Return one generic HR-style interview question."""
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": _USER_PROMPT},
            ],
            temperature=0.7,
            max_tokens=80,
        )

        return response.choices[0].message.content.strip()

    except Exception as exc:
        print(f"⚠️ fallback_qa_generator error: {exc}")
        return _FALLBACK