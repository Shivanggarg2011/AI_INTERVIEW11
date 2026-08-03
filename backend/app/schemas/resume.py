from datetime import datetime

from pydantic import BaseModel, Field


class ResumeOut(BaseModel):
    id: str
    filename: str
    extracted_data: dict
    created_at: datetime

    model_config = {"from_attributes": True}


class JobDescriptionRequest(BaseModel):
    text: str = Field(min_length=20)
    interview_id: str | None = None


class JobDescriptionOut(BaseModel):
    id: str
    extracted_data: dict
    created_at: datetime

    model_config = {"from_attributes": True}
