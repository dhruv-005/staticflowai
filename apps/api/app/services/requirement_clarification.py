"""StaticFlowAI Requirement Clarification Service"""

from typing import Optional, List, Dict, Any, Tuple
from pydantic import BaseModel, Field, validator


# ─── Clarification Question Schemas ────────────────────────────────────

class ClarificationQuestion(BaseModel):
    """A clarification question for a requirement."""
    id: str = Field(description="Unique question identifier")
    question: str = Field(description="The clarification question text")
    category: str = Field(
        default="general", description="Category of question"
    )
    priority: str = Field(
        default="medium", description="Priority: low, medium, high"
    )
    related_field: Optional[str] = Field(
        default=None, description="Related prompt field"
    )
    options: Optional[List[str]] = Field(
        default=None, description="Optional predefined options"
    )

    @validator("question")
    def validate_question(cls, v):
        if not v or not v.strip():
            raise ValueError("Clarification question cannot be empty")
        return v.strip()


class ClarificationAnswer(BaseModel):
    """A user's answer to a clarification question."""
    question_id: str = Field(description="Question ID being answered")
    answer: str = Field(description="The user's answer")
    timestamp: Optional[str] = Field(
        default=None, description="Answer timestamp"
    )

    @validator("answer")
    def validate_answer(cls, v):
        if not v or not v.strip():
            raise ValueError("Answer cannot be empty")
        return v.strip()


class ClarificationSession(BaseModel):
    """A clarification session tracking questions and answers."""
    request_id: str = Field(description="Associated generation request ID")
    questions: List[ClarificationQuestion] = Field(
        default_factory=list
    )
    answers: Dict[str, ClarificationAnswer] = Field(
        default_factory=dict
    )
    status: str = Field(
        default="pending", description="Session status: pending, completed"
    )
    original_prompt: str = Field(
        description="Original user prompt before clarification"
    )
    final_prompt: Optional[str] = Field(
        default=None, description="Final prompt after clarification"
    )

    def add_question(self, question: ClarificationQuestion) -> None:
        """Add a question to the session."""
        self.questions.append(question)

    def add_answer(self, question_id: str, answer: str) -> Optional[ClarificationAnswer]:
        """Add an answer to a question."""
        from datetime import datetime
        clarification_answer = ClarificationAnswer(
            question_id=question_id, answer=answer,
            timestamp=datetime.utcnow().isoformat() if not answer else None
        )
        self.answers[question_id] = clarification_answer
        
        # Check if all questions have been answered
        if len(self.answers) >= len(self.questions):
            self.status = "completed"
            # Generate final prompt from answers
            self.final_prompt = self._generate_final_prompt()
        
        return clarification_answer

    def _generate_final_prompt(self) -> str:
        """Generate the final prompt incorporating user answers."""
        # Start with original prompt
        parts = [self.original_prompt]
        
        # Append answers
        for question in self.questions:
            answer = self.answers.get(question.id)
            if answer:
                parts.append(f"Q: {question.question}")
                parts.append(f"A: {answer.answer}")
        
        # Combine into a coherent prompt
        return " ".join(parts)

    def has_unanswered_questions(self) -> bool:
        """Check if there are unanswered questions."""
        answered_ids = set(self.answers.keys())
        question_ids = {q.id for q in self.questions}
        return len(answered_ids & question_ids) < len(question_ids)


# ─── Clarification Service ──────────────────────────────────────────────

class ClarificationService:
    """Service for managing requirement clarification workflow."""

    def __init__(self):
        self.sessions: Dict[str, ClarificationSession] = {}

    def create_session(
        self,
        request_id: str,
        original_prompt: str,
        questions: List[ClarificationQuestion],
    ) -> ClarificationSession:
        """Create a new clarification session."""
        session = ClarificationSession(
            request_id=request_id,
            original_prompt=original_prompt,
            status="pending",
        )
        
        for question in questions:
            session.add_question(question)
        
        self.sessions[request_id] = session
        return session

    def get_session(self, request_id: str) -> ClarificationSession | None:
        """Get a clarification session by request ID."""
        return self.sessions.get(request_id)

    def submit_answer(
        self,
        request_id: str,
        question_id: str,
        answer: str,
    ) -> Tuple[Optional[ClarificationAnswer], bool]:
        """Submit an answer to a clarification question."""
        session = self.sessions.get(request_id)
        if not session:
            return None, False
        
        answer_obj = session.add_answer(question_id, answer)
        if answer_obj is None:
            return None, False
        
        return answer_obj, session.status == "completed"

    def get_unanswered_questions(self, request_id: str) -> List[ClarificationQuestion]:
        """Get questions that still need answers."""
        session = self.sessions.get(request_id)
        if not session:
            return []
        
        return session.get_unanswered_questions()

    def should_proceed_to_generation(self, request_id: str) -> bool:
        """Check if clarification is complete and generation can proceed."""
        session = self.sessions.get(request_id)
        if not session:
            return False
        
        return session.status == "completed" and session.final_prompt is not None

    def get_clarification_summary(self, request_id: str) -> Dict[str, Any]:
        """Get a summary of the clarification session."""
        session = self.sessions.get(request_id)
        if not session:
            return {"status": "not_found"}
        
        return {
            "status": session.status,
            "total_questions": len(session.questions),
            "answered_questions": len(session.answers),
            "unanswered_questions": len(session.get_unanswered_questions(request_id)),
            "has_final_prompt": session.final_prompt is not None,
        }
