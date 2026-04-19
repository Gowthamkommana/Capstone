"""
config.py — Centralized configuration loader for VocaHire.

All API keys and settings are read from the .env file.
Never hardcode secrets in source files.
"""

import os
from dotenv import load_dotenv

# Load .env from the project root
load_dotenv()

# =========================
# 🔑 API KEYS
# =========================

GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
DEEPGRAM_API_KEY: str = os.getenv("DEEPGRAM_API_KEY", "")

# =========================
# 🤖 MODEL CONFIG (Groq)
# =========================

MODEL_NAME: str = "llama-3.1-8b-instant"

# =========================
# 🎯 INTERVIEW SETTINGS
# =========================

MAX_RESUME_QUESTIONS: int = 1
MAX_FALLBACK_QUESTIONS: int = 1

# =========================
# 📁 PATHS
# =========================

USERS_DIR: str = "users"
DATA_DIR: str = "data"
LOGS_DIR: str = os.path.join(DATA_DIR, "logs")
RECORDINGS_DIR: str = os.path.join(DATA_DIR, "recordings")

# =========================
# 🎙️ AUDIO SETTINGS
# =========================

AUDIO_SAMPLE_RATE: int = 16000
AUDIO_FRAME_DURATION_MS: int = 20
VAD_AGGRESSIVENESS: int = 2
SILENCE_LIMIT_SECONDS: float = 1.5

# =========================
# 🔊 TTS SETTINGS
# =========================

TTS_SPEECH_RATE: int = 160
TTS_VOLUME: float = 1.0

# =========================
# ✅ VALIDATION
# =========================

def validate_config() -> None:
    """Raise an error if required keys are missing."""
    missing = []

    if not GROQ_API_KEY:
        missing.append("GROQ_API_KEY")

    if not DEEPGRAM_API_KEY:
        missing.append("DEEPGRAM_API_KEY")

    if missing:
        raise EnvironmentError(
            f"Missing required environment variables: {', '.join(missing)}\n"
            "Make sure your .env file is correctly set."
        )