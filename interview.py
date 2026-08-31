from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, Field

class CreateInterviewRequest(BaseModel):
    candidate_id: str
    job_id: str
    mode: Literal["text"] = "text"
    interview_type: Literal["technical","behavioral","mixed","situational","project"] = "technical"
    question_count: int = Field(10, ge=1, le=50)
    difficulty: Literal["easy","medium","hard","adaptive"] = "adaptive"
    candidate_context: dict[str, Any] = {}
    job_context: dict[str, Any] = {}

class AnswerRequest(BaseModel):
    question_id: str
    answer: str = Field(min_length=1, max_length=12000)
    client_timestamp: datetime | None = None

class EvaluateRequest(BaseModel):
    question: str
    competency: str
    answer: str
    expected_evidence: list[str] = []

class ActionResponse(BaseModel):
    action: Literal["ask_question","follow_up","complete"]
    question_id: str | None = None
    question: str | None = None
    competency: str | None = None
    question_type: str | None = None
    difficulty: int | None = None
    message: str | None = None

class EvaluationResponse(BaseModel):
    question_id: str | None = None
    answer_quality: dict[str, float]
    overall_score: float
    evidence: list[str]
    strengths: list[str]
    gaps: list[str]
    confidence: float
    needs_followup: bool
    followup_reason: str
