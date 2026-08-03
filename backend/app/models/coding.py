import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


def _uuid() -> str:
    return str(uuid.uuid4())


class CodingProblem(Base):
    __tablename__ = "ai_interview_coding_problems"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    interview_id: Mapped[str | None] = mapped_column(ForeignKey("ai_interview_interviews.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False)  # e.g. Arrays, DP, Graphs
    difficulty: Mapped[str] = mapped_column(String(16), nullable=False)  # easy | medium | hard
    languages: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    starter_code: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)  # {language: code}
    test_cases: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    # test_cases entries: {"input": str, "expected_output": str, "is_hidden": bool}
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    submissions: Mapped[list["CodingSubmission"]] = relationship(
        back_populates="problem", cascade="all, delete-orphan"
    )


class CodingSubmission(Base):
    __tablename__ = "ai_interview_coding_submissions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    problem_id: Mapped[str] = mapped_column(ForeignKey("ai_interview_coding_problems.id"), nullable=False)
    language: Mapped[str] = mapped_column(String(32), nullable=False)
    source_code: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="pending")
    # status: pending | passed | partial | failed | error
    test_results: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    # entries: {"is_hidden": bool, "passed": bool, "input": str|None, "expected_output": str|None,
    #           "actual_output": str, "stderr": str, "time_seconds": float|None}
    # (input/expected_output are omitted for hidden cases in API responses, kept here for review)
    passed_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    ai_evaluation: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    # {"correctness": 0-100, "complexity": "...", "code_quality": 0-100, "edge_cases": [...], "explanation": "..."}
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    problem: Mapped["CodingProblem"] = relationship(back_populates="submissions")
