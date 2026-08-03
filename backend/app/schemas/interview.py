from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class InterviewType(str, Enum):
    technical = "technical"
    behavioral = "behavioral"
    mixed = "mixed"


class Difficulty(str, Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"
    adaptive = "adaptive"


class StartInterviewRequest(BaseModel):
    interview_type: InterviewType = InterviewType.technical
    difficulty: Difficulty = Difficulty.adaptive
    duration_minutes: int = Field(default=30, ge=5, le=120)
    topics: list[str] = Field(default_factory=list, description="Optional topic hints, e.g. ['React', 'System Design']")
    resume_id: str | None = Field(default=None, description="Optional resume (from /resume/upload) to personalize questions")
    job_description_id: str | None = Field(
        default=None, description="Optional job description (from /job-description) to tailor questions"
    )


class QuestionOut(BaseModel):
    id: str
    text: str
    category: str
    difficulty: str
    is_followup: bool
    order_index: int

    model_config = {"from_attributes": True}


class StartInterviewResponse(BaseModel):
    interview_id: str
    status: str
    first_question: QuestionOut


class SubmitAnswerRequest(BaseModel):
    interview_id: str
    question_id: str
    answer_text: str = Field(min_length=1)


class AnswerScores(BaseModel):
    technical_knowledge: float
    communication: float
    confidence: float
    problem_solving: float
    accuracy: float
    depth: float
    clarity: float
    vocabulary: float
    overall: float


class SubmitAnswerResponse(BaseModel):
    evaluation: AnswerScores
    evaluation_reasoning: str
    interview_status: str
    next_question: QuestionOut | None = None


class EndInterviewRequest(BaseModel):
    interview_id: str


class EndInterviewResponse(BaseModel):
    interview_id: str
    status: str
    report_ready: bool


class TranscriptEntry(BaseModel):
    question: str
    category: str
    is_followup: bool
    answer: str
    scores: AnswerScores
    reasoning: str


class ReportOut(BaseModel):
    interview_id: str
    overall_score: float
    radar_data: dict[str, float]
    strengths: list[str]
    weaknesses: list[str]
    summary: str
    learning_roadmap: list[str]
    recommended_leetcode_topics: list[str]
    recommended_resources: list[str]
    transcript: list[TranscriptEntry]
    created_at: datetime

    model_config = {"from_attributes": True}
