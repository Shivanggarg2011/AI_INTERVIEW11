from datetime import datetime

from pydantic import BaseModel, Field


class CoachingSummaryRequest(BaseModel):
    interview_id: str
    face_visible_pct: float = Field(ge=0, le=100)
    eye_contact_pct: float = Field(ge=0, le=100)
    head_direction_breakdown: dict[str, float] = Field(default_factory=dict)
    speaking_seconds: float = Field(ge=0)
    silence_seconds: float = Field(ge=0)


class CoachingSummaryOut(BaseModel):
    interview_id: str
    face_visible_pct: float
    eye_contact_pct: float
    head_direction_breakdown: dict[str, float]
    speaking_seconds: float
    silence_seconds: float
    created_at: datetime

    model_config = {"from_attributes": True}
