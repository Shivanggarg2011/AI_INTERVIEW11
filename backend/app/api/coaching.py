from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.coaching import CoachingSummary
from app.models.interview import Interview
from app.schemas.coaching import CoachingSummaryOut, CoachingSummaryRequest
from app.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/ai-interview/coaching", tags=["ai-interview-coaching"])

"""
Coaching metrics (face visibility, eye contact, head direction, speaking/silence
duration) are informational only, computed client-side from the camera/mic during
a voice interview. They are stored here, completely separate from Interview/Answer/
Report, and are never read by interview_engine, evaluation_service, or report_service.
Do not wire this into scoring — see the module-level docstring on CoachingSummary.
"""


@router.post("/summary", response_model=CoachingSummaryOut)
async def upsert_coaching_summary(req: CoachingSummaryRequest, db: Session = Depends(get_db)) -> CoachingSummaryOut:
    interview = db.get(Interview, req.interview_id)
    if interview is None:
        raise HTTPException(status_code=404, detail=f"Interview {req.interview_id} not found")

    existing = db.query(CoachingSummary).filter(CoachingSummary.interview_id == req.interview_id).one_or_none()
    if existing is None:
        existing = CoachingSummary(interview_id=req.interview_id)
        db.add(existing)

    existing.face_visible_pct = req.face_visible_pct
    existing.eye_contact_pct = req.eye_contact_pct
    existing.head_direction_breakdown = req.head_direction_breakdown
    existing.speaking_seconds = req.speaking_seconds
    existing.silence_seconds = req.silence_seconds

    db.commit()
    db.refresh(existing)
    return CoachingSummaryOut.model_validate(existing)


@router.get("/summary/{interview_id}", response_model=CoachingSummaryOut)
async def get_coaching_summary(interview_id: str, db: Session = Depends(get_db)) -> CoachingSummaryOut:
    summary = db.query(CoachingSummary).filter(CoachingSummary.interview_id == interview_id).one_or_none()
    if summary is None:
        raise HTTPException(status_code=404, detail=f"No coaching summary for interview {interview_id}")
    return CoachingSummaryOut.model_validate(summary)
