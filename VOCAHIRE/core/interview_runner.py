"""
core/interview_runner.py

Orchestrates a full VocaHire interview session:
  1. Authenticate the user (login / register)
  2. Upload & parse the resume (if needed)
  3. Run the voice interview loop
  4. Save the session log to users/<username>/logs/
"""

from __future__ import annotations

import json
import os
import shutil
import time
from dataclasses import asdict
from pathlib import Path

from config import USERS_DIR
from core.auth import authenticate
from agents.interview_agent import InterviewSession
from agents.feedback_engine import generate_feedback
from audio.vad_listener import record_with_vad
from audio.stt_transcriber import transcribe_audio
from audio.tone_analysis import compute_hesitation_score
from audio.tts_speaker import speak
from resume.resume_parser import parse_resume


# ── Helpers ────────────────────────────────────────────────────────────────────

def _user_paths(username: str) -> dict[str, Path]:
    base = Path(USERS_DIR) / username
    return {
        "base": base,
        "resume_dir": base / "resume",
        "logs_dir": base / "logs",
        "resume_pdf": base / "resume" / "Resume.pdf",
        "parsed_resume": base / "resume" / "parsed_resume.json",
    }


def _ensure_resume(paths: dict[str, Path]) -> bool:
    """
    Ensure the user has a resume on disk.
    If not, prompt them to provide the PDF path.

    Returns True if a resume is available, False otherwise.
    """
    paths["resume_dir"].mkdir(parents=True, exist_ok=True)

    want_upload = input("📄 Upload a new resume? (y/n): ").strip().lower() == "y"

    if want_upload:
        src = input("📂 Full path to your Resume.pdf: ").strip().strip('"')
        try:
            shutil.copy(src, paths["resume_pdf"])
            print(f"✅ Resume saved to {paths['resume_pdf']}")
        except Exception as exc:
            print(f"❌ Could not copy resume: {exc}")
            return False
    else:
        if not paths["resume_pdf"].exists():
            print("⚠️ No existing resume found. Please upload one.")
            return False

    return True


def _ensure_parsed_resume(paths: dict[str, Path]) -> bool:
    """
    Parse the resume PDF into JSON if not already done.

    Returns True if parsed_resume.json exists, False otherwise.
    """
    if paths["parsed_resume"].exists():
        print("✅ Resume already parsed.")
        return True

    if not paths["resume_pdf"].exists():
        print("⚠️ Resume PDF not found — skipping parsing.")
        return False

    print("📄 Parsing resume...")
    try:
        parse_resume(paths["resume_pdf"], paths["parsed_resume"])
        return True
    except Exception as exc:
        print(f"❌ Resume parsing failed: {exc}")
        return False

# ── Main interview loop ────────────────────────────────────────────────────────

def _interview_loop(session: InterviewSession, logs_dir: Path) -> None:
    """Run questions → record → transcribe → feedback until done."""
    log_entries = []

    while True:
        question = session.get_next_question()
        if not question:
            print("\n No more questions.")
            break

        print(f"\n Interviewer: {question}")
        speak(question)

        # small delay so speaker finishes
        import time
        time.sleep(0.5)

        audio_path = record_with_vad()
        if not audio_path:
            print(" No audio captured — skipping question.")
            continue
 
        answer = transcribe_audio(audio_path).strip()
        if not answer: 
            print(" Could not transcribe audio — skipping question.")
            continue 
        print(f" You said: {answer}")
 
        # Tone analysis
        hesitation = compute_hesitation_score(audio_path)
        print(f"Hesitation score: {hesitation}%")
        if hesitation > 35:
            print(" You sounded a bit hesitant — that's okay, keep going!")
        else:
            print(" Great confidence!")

        # AI feedback
        feedback = generate_feedback(question, answer, hesitation)
        print(f"🗣️  Feedback: {feedback}")
        speak(feedback)

        session.submit_answer(answer, hesitation, feedback)

        log_entries.append({
            "question": question,
            "answer": answer,
            "hesitation_score": hesitation,
            "feedback": feedback,
        })

    # Save session log
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_path = logs_dir / f"interview_{int(time.time())}.json"
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(log_entries, f, indent=2, ensure_ascii=False)
    print(f"\n📝 Interview log saved → {log_path}")
    print("🎉 Interview complete. Great job!")


# ── Public entry point ─────────────────────────────────────────────────────────

def run_interview() -> None:
    """Top-level function called by main.py."""

    # 1. Auth
    username = authenticate()
    if not username: 
        print("👋 Exiting — please register then log in.")
        return

    paths = _user_paths(username)

    # 2. Resume 
    if not _ensure_resume(paths):
        return
    _ensure_parsed_resume(paths)

    # 3. Interview
    print("\n🎙️  Starting interview...\n")
    session = InterviewSession(parsed_resume_path=str(paths["parsed_resume"]))
    _interview_loop(session, paths["logs_dir"])
