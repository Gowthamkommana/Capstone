"""
main.py — VocaHire entry point.

Run with:
    python main.py
"""

from config import validate_config
from core.interview_runner import run_interview

if __name__ == "__main__":
    validate_config()
    run_interview()
