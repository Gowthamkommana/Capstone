"""
audio/vad_listener.py

Voice Activity Detection recorder — fixed for:
- Problem 1: Background noise gate (ignores quiet sounds)
- Problem 2: Stops quickly after speech ends
- Problem 3: Delay before recording (lets TTS finish speaking)
- Problem 6: Higher VAD aggressiveness (ignores noise)
"""

import os
import time
from collections import deque

import numpy as np
import pyaudio
import soundfile as sf
import webrtcvad

from config import (
    AUDIO_FRAME_DURATION_MS,
    AUDIO_SAMPLE_RATE,
    RECORDINGS_DIR,
    SILENCE_LIMIT_SECONDS,
    VAD_AGGRESSIVENESS,
)

# Minimum RMS volume to consider as real speech (noise gate)
# Sounds below this are ignored even if VAD says "speech"
NOISE_GATE_RMS = 800  # raise to 1200 if still picking up background noise


def _rms(chunk: bytes) -> float:
    """Compute RMS volume of an audio chunk."""
    arr = np.frombuffer(chunk, dtype=np.int16).astype(np.float32)
    return float(np.sqrt(np.mean(arr ** 2))) if len(arr) > 0 else 0.0


def record_with_vad(tts_delay: float = 1.5) -> str | None:
    """
    Record audio using Voice Activity Detection.

    Args:
        tts_delay: Seconds to wait before opening mic (lets TTS speaker finish).

    Returns:
        Path to the saved .wav file, or None if no audio was captured.
    """
    # ✅ FIX 3: Wait for TTS to finish before opening mic
    if tts_delay > 0:
        time.sleep(tts_delay)

    vad = webrtcvad.Vad(VAD_AGGRESSIVENESS)  # ✅ FIX 6: set in config
    frame_size = int(AUDIO_SAMPLE_RATE * AUDIO_FRAME_DURATION_MS / 1000)

    p = pyaudio.PyAudio()
    try:
        stream = p.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=AUDIO_SAMPLE_RATE,
            input=True,
            frames_per_buffer=frame_size,
        )
    except Exception as exc:
        print(f"❌ Could not open audio stream: {exc}")
        p.terminate()
        return None

    print("🎙️ Listening... (speak now)")

    recording = False
    frames: list[bytes] = []
    silence_counter = 0.0
    pre_speech_buffer: deque[bytes] = deque(maxlen=5)  # shorter pre-buffer

    try:
        while True:
            try:
                chunk = stream.read(frame_size, exception_on_overflow=False)
            except Exception as exc:
                print(f"❌ Mic read error: {exc}")
                break

            chunk_rms = _rms(chunk)

            # ✅ FIX 1 & 6: Noise gate — ignore chunks below RMS threshold
            # even if VAD says "speech"
            is_loud_enough = chunk_rms > NOISE_GATE_RMS
            try:
                is_vad_speech = vad.is_speech(chunk, AUDIO_SAMPLE_RATE)
            except Exception:
                is_vad_speech = False

            is_speech = is_vad_speech and is_loud_enough

            pre_speech_buffer.append(chunk)

            if is_speech:
                if not recording:
                    print("🟢 Recording started")
                    frames.extend(pre_speech_buffer)
                    recording = True
                frames.append(chunk)
                silence_counter = 0.0

            elif recording:
                # ✅ FIX 2: Count silence quickly and stop
                silence_counter += AUDIO_FRAME_DURATION_MS / 1000.0
                frames.append(chunk)
                if silence_counter > SILENCE_LIMIT_SECONDS:
                    print("🔴 Recording stopped")
                    break

    finally:
        try:
            stream.stop_stream()
            stream.close()
        except Exception:
            pass
        p.terminate()

    if not frames:
        print("⚠️ No speech detected.")
        return None

    os.makedirs(RECORDINGS_DIR, exist_ok=True)
    audio_np = np.frombuffer(b"".join(frames), dtype=np.int16)

    # ✅ Extra: trim trailing silence from saved file
    # Find last frame with meaningful volume
    chunk_size = AUDIO_SAMPLE_RATE // 4  # 250ms chunks
    last_speech_idx = len(audio_np)
    for i in range(len(audio_np) - chunk_size, 0, -chunk_size):
        chunk_arr = audio_np[i:i+chunk_size].astype(np.float32)
        if np.sqrt(np.mean(chunk_arr**2)) > NOISE_GATE_RMS // 2:
            last_speech_idx = i + chunk_size
            break

    # Keep 0.3s after last speech
    trim_end = min(last_speech_idx + int(AUDIO_SAMPLE_RATE * 0.3), len(audio_np))
    audio_np = audio_np[:trim_end]

    filename = os.path.join(RECORDINGS_DIR, f"recording_{int(time.time())}.wav")
    sf.write(filename, audio_np, AUDIO_SAMPLE_RATE)
    duration = len(audio_np) / AUDIO_SAMPLE_RATE
    print(f"💾 Saved ({round(duration,1)}s): {filename}")
    return filename