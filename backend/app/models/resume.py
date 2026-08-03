import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


def _uuid() -> str:
    return str(uuid.uuid4())


class Resume(Base):
    __tablename__ = "ai_interview_resumes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    interview_id: Mapped[str | None] = mapped_column(ForeignKey("ai_interview_interviews.id"), nullable=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    extracted_data: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    # extracted_data: {"projects": [...], "skills": [...], "education": [...],
    #                   "experience": [...], "certifications": [...], "achievements": [...]}
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class JobDescription(Base):
    __tablename__ = "ai_interview_job_descriptions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    interview_id: Mapped[str | None] = mapped_column(ForeignKey("ai_interview_interviews.id"), nullable=True)
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    extracted_data: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    # extracted_data: {"role_title": str, "seniority": str, "required_skills": [...],
    #                   "responsibilities": [...], "keywords": [...]}
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
