import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


def _uuid() -> str:
    return str(uuid.uuid4())


class CoachingSummary(Base):
    """Camera/mic-derived coaching metrics for a single interview.

    Deliberately isolated from Interview/Question/Answer/Report — these signals are
    coaching feedback only (per the spec's explicit rule) and must never factor into
    AnswerScores, the report's overall_score, or any hiring-relevant evaluation.
    """

    __tablename__ = "ai_interview_coaching_summaries"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    interview_id: Mapped[str] = mapped_column(ForeignKey("ai_interview_interviews.id"), unique=True, nullable=False)
    face_visible_pct: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    eye_contact_pct: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    head_direction_breakdown: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    # e.g. {"center": 72.0, "left": 10.0, "right": 8.0, "up": 5.0, "down": 5.0} (percent of samples)
    speaking_seconds: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    silence_seconds: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
