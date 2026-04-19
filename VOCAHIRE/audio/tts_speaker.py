"""
audio/tts_speaker.py

Text-to-speech using pyttsx3 (offline, no API key required).
The engine is initialised once at import time to avoid repeated startup cost.
"""

import pyttsx3

from config import TTS_SPEECH_RATE, TTS_VOLUME

_engine = pyttsx3.init()
_engine.setProperty("rate", TTS_SPEECH_RATE)
_engine.setProperty("volume", TTS_VOLUME)


def speak(text: str) -> None:
    """Read *text* aloud via the system TTS engine."""
    print(f"🔊 Speaking: {text}")
    _engine.say(text)
    _engine.runAndWait()
