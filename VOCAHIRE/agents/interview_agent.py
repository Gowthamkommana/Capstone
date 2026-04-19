"""
agents/interview_agent.py

Manages interview flow: general → resume-based → fallback questions.
State is encapsulated in InterviewSession to avoid module-level globals.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional

from config import MAX_RESUME_QUESTIONS, MAX_FALLBACK_QUESTIONS
from agents.general_qa_generator import generate_general_question 
from agents.resume_qa_generator import generate_resume_question 
from agents.fallback_qa_generator import generate_fallback_question 


@dataclass
class QAPair:
    question: str
    answer: str
    hesitation_score: float
    feedback: str


class InterviewSession:
    """
    Holds all state for a single interview run.

    Usage:
        session = InterviewSession(parsed_resume_path="users/alice/resume/parsed_resume.json")
        question = session.get_next_question()
        session.submit_answer(answer_text, hesitation, feedback)
    """

    def __init__(self, parsed_resume_path: str) -> None:
        self.parsed_resume_path = parsed_resume_path
        self._resume_count = 0
        self._fallback_count = 0
        self._general_asked = False
        self._finished = False
        self.current_question: str = ""
        self.history: list[QAPair] = []

    @property
    def is_finished(self) -> bool:
        return self._finished

    def get_next_question(self) -> Optional[str]:
        """Return the next question, or None when the interview is over."""
        if self._finished:
            return None

        # Introductory general question
        if not self._general_asked:
            q = generate_general_question()
            self.current_question = q
            self._general_asked = True
            return q

        # Resume-based question
        if self._resume_count < MAX_RESUME_QUESTIONS:
            q = generate_resume_question(self.parsed_resume_path)
            if q:
                self._resume_count += 1
                self.current_question = q
                return q

        # Fallback question
        if self._fallback_count < MAX_FALLBACK_QUESTIONS:
            q = generate_fallback_question()
            self._fallback_count += 1
            self.current_question = q
            return q

        # All questions exhausted
        self._finished = True
        return None

    def submit_answer(
        self, answer: str, hesitation_score: float, feedback: str
    ) -> None:
        """Record the candidate's answer and advance the session."""
        if self._finished:
            return
        self.history.append(
            QAPair(
                question=self.current_question,
                answer=answer,
                hesitation_score=hesitation_score,
                feedback=feedback,
            )
        )
        total = 1 + MAX_RESUME_QUESTIONS + MAX_FALLBACK_QUESTIONS
        if len(self.history) >= total:
            self._finished = True
