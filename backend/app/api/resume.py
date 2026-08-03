from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.resume import JobDescription, Resume
from app.schemas.resume import JobDescriptionOut, JobDescriptionRequest, ResumeOut
from app.services import resume_service
from app.services.llm_service import LLMServiceError
from app.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/ai-interview", tags=["ai-interview-resume"])

_MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10MB


@router.post("/resume/upload", response_model=ResumeOut)
async def upload_resume(
    file: UploadFile = File(...),
    interview_id: str | None = Form(default=None),
    db: Session = Depends(get_db),
) -> ResumeOut:
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF resumes are supported")

    file_bytes = await file.read()
    if len(file_bytes) > _MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="Resume file is too large (max 10MB)")

    try:
        raw_text = resume_service.extract_pdf_text(file_bytes)
        extracted = await resume_service.extract_resume_info(raw_text)
    except resume_service.ResumeServiceError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except LLMServiceError as exc:
        logger.error("Resume extraction failed: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    resume = Resume(
        interview_id=interview_id,
        filename=file.filename or "resume.pdf",
        raw_text=raw_text,
        extracted_data=extracted,
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return ResumeOut.model_validate(resume)


@router.get("/resume/{resume_id}", response_model=ResumeOut)
async def get_resume(resume_id: str, db: Session = Depends(get_db)) -> ResumeOut:
    resume = db.get(Resume, resume_id)
    if resume is None:
        raise HTTPException(status_code=404, detail=f"Resume {resume_id} not found")
    return ResumeOut.model_validate(resume)


@router.post("/job-description", response_model=JobDescriptionOut)
async def submit_job_description(req: JobDescriptionRequest, db: Session = Depends(get_db)) -> JobDescriptionOut:
    try:
        extracted = await resume_service.extract_job_description_info(req.text)
    except LLMServiceError as exc:
        logger.error("Job description extraction failed: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    jd = JobDescription(interview_id=req.interview_id, raw_text=req.text, extracted_data=extracted)
    db.add(jd)
    db.commit()
    db.refresh(jd)
    return JobDescriptionOut.model_validate(jd)


@router.get("/job-description/{jd_id}", response_model=JobDescriptionOut)
async def get_job_description(jd_id: str, db: Session = Depends(get_db)) -> JobDescriptionOut:
    jd = db.get(JobDescription, jd_id)
    if jd is None:
        raise HTTPException(status_code=404, detail=f"Job description {jd_id} not found")
    return JobDescriptionOut.model_validate(jd)
