"""
agents/general_qa_generator.py

Generates a general introductory interview question using Groq (LLaMA 3).
"""

from groq import Groq
from config import GROQ_API_KEY, MODEL_NAME

# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)

_FALLBACK = "Tell me about yourself."

def generate_general_question() -> str:
    """Return one short, natural introductory interview question."""
    
    prompt = (
        "You are an AI HR assistant. Generate one professional introductory question "
        "that an interviewer might ask at the beginning of an interview. "
        "The question should be short and natural.\n\n"
        "Only return the question. Do not include any explanation."
    )

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": "You are a professional HR interviewer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=60,
        )

        return response.choices[0].message.content.strip()

    except Exception as exc:
        print(f"⚠️ general_qa_generator error: {exc}")
        return _FALLBACK 