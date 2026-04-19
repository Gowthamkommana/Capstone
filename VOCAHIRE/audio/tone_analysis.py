"""
audio/tone_analysis.py

Computes hesitation score — fixed for:
- Problem 5: Only counts hesitation during ACTUAL speech, ignores noise floor
"""

import contextlib
import wave

import numpy as np
import webrtcvad

_SUPPORTED_RATES = (8000, 16000, 32000, 48000)
_FRAME_DURATION_MS = 30

# Only count frames above this RMS as part of "the speaking window"
# Frames below this are background noise and excluded from scoring
NOISE_FLOOR_RMS = 600


def _analyze_audio(wav_path: str):
    """
    Returns (speech_frames, silence_frames, noise_frames).
    Only frames within the speaking window are counted for hesitation.
    """
    vad = webrtcvad.Vad(2)

    with contextlib.closing(wave.open(wav_path, "rb")) as wf:
        sample_rate = wf.getframerate()
        channels = wf.getnchannels()
        width = wf.getsampwidth()
        audio = wf.readframes(wf.getnframes())

    if channels != 1 or width != 2 or sample_rate not in _SUPPORTED_RATES:
        raise ValueError(
            f"Unsupported WAV format (channels={channels}, "
            f"width={width}, rate={sample_rate})."
        )

    frame_bytes = int(sample_rate * _FRAME_DURATION_MS / 1000) * 2
    speech_frames = 0
    silence_frames = 0  # pauses between speech (true hesitation)
    noise_frames = 0    # below noise floor (excluded from score)

    frames_list = []
    for i in range(0, len(audio), frame_bytes):
        frame = audio[i:i + frame_bytes]
        if len(frame) < frame_bytes:
            break
        frames_list.append(frame)

    if not frames_list:
        return 0, 0, 0

    # Find the speaking window: from first to last speech frame
    speech_indices = []
    for idx, frame in enumerate(frames_list):
        arr = np.frombuffer(frame, dtype=np.int16).astype(np.float32)
        rms = float(np.sqrt(np.mean(arr**2)))
        try:
            is_vad = vad.is_speech(frame, sample_rate)
        except Exception:
            is_vad = False
        if is_vad and rms > NOISE_FLOOR_RMS:
            speech_indices.append(idx)

    if not speech_indices:
        return 0, 0, len(frames_list)

    first_speech = speech_indices[0]
    last_speech = speech_indices[-1]

    # Only score frames between first and last speech frame
    for idx in range(first_speech, last_speech + 1):
        frame = frames_list[idx]
        arr = np.frombuffer(frame, dtype=np.int16).astype(np.float32)
        rms = float(np.sqrt(np.mean(arr**2)))
        try:
            is_vad = vad.is_speech(frame, sample_rate)
        except Exception:
            is_vad = False

        if is_vad and rms > NOISE_FLOOR_RMS:
            speech_frames += 1
        else:
            silence_frames += 1  # genuine pause = hesitation

    # Frames outside speaking window = noise (not scored)
    noise_frames = len(frames_list) - (last_speech - first_speech + 1)

    return speech_frames, silence_frames, noise_frames


def compute_hesitation_score(wav_path: str) -> float:
    """
    Return hesitation score (0-100) based only on pauses WITHIN speech.
    Background noise before/after speaking is excluded.

    Higher score = more pausing/hesitation during actual speech.
    """
    try:
        speech, silence, noise = _analyze_audio(wav_path)
        total_in_window = speech + silence
        if total_in_window == 0:
            return 0.0
        score = round((silence / total_in_window) * 100, 2)
        return score
    except Exception as exc:
        print(f"⚠️ Tone analysis error: {exc}")
        return 0.0