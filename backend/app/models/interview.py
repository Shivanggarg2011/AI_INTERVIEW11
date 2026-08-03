import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


def _uuid() -> str:
    return str(uuid.uuid4())


class Interview(Base):
    __tablename__ = "ai_interview_interviews"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    interview_type: Mapped[str] = mapped_column(String(32), nullable=False)  # technical | behavioral | mixed
    difficulty: Mapped[str] = mapped_column(String(16), nullable=False)  # easy | medium | hard | adaptive
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="in_progress")  # in_progress | completed
    covered_topics: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    mentioned_technologies: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    question_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    resume_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    job_description_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    questions: Mapped[list["Question"]] = relationship(back_populates="interview", cascade="all, delete-orphan")
    report: Mapped["Report | None"] = relationship(back_populates="interview", cascade="all, delete-orphan", uselist=False)


class Question(Base):
    __tablename__ = "ai_interview_questions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    interview_id: Mapped[str] = mapped_column(ForeignKey("ai_interview_interviews.id"), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    difficulty: Mapped[str] = mapped_column(String(16), nullable=False)
    is_followup: Mapped[bool] = mapped_column(default=False)
    parent_question_id: Mapped[str | None] = mapped_column(ForeignKey("ai_interview_questions.id"), nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    interview: Mapped["Interview"] = relationship(back_populates="questions")
    answer: Mapped["Answer | None"] = relationship(back_populates="question", cascade="all, delete-orphan", uselist=False)


class Answer(Base):
    __tablename__ = "ai_interview_answers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    question_id: Mapped[str] = mapped_column(ForeignKey("ai_interview_questions.id"), unique=True, nullable=False)
    interview_id: Mapped[str] = mapped_column(ForeignKey("ai_interview_interviews.id"), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    scores: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    reasoning: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    question: Mapped["Question"] = relationship(back_populates="answer")


class Report(Base):
    __tablename__ = "ai_interview_reports"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    interview_id: Mapped[str] = mapped_column(ForeignKey("ai_interview_interviews.id"), unique=True, nullable=False)
    overall_score: Mapped[float] = mapped_column(Float, nullable=False)
    radar_data: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    strengths: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    weaknesses: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    summary: Mapped[str] = mapped_column(Text, nullable=False, default="")
    learning_roadmap: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    recommended_leetcode_topics: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    recommended_resources: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    interview: Mapped["Interview"] = relationship(back_populates="report")
