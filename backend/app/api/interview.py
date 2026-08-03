from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.interview import Interview, Question, Report
from app.schemas.interview import (
    AnswerScores,
    EndInterviewRequest,
    EndInterviewResponse,
    QuestionOut,
    ReportOut,
    StartInterviewRequest,
    StartInterviewResponse,
    SubmitAnswerRequest,
    SubmitAnswerResponse,
    TranscriptEntry,
)
from app.services import interview_engine, report_service
from app.services.llm_service import LLMServiceError
from app.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/ai-interview", tags=["ai-interview"])


@router.post("/start", response_model=StartInterviewResponse)
async def start_interview(req: StartInterviewRequest, db: Session = Depends(get_db)) -> StartInterviewResponse:
    try:
        interview, question = await interview_engine.start_interview(
            db,
            req.interview_type.value,
            req.difficulty.value,
            req.duration_minutes,
            req.topics,
            req.resume_id,
            req.job_description_id,
        )
    except LLMServiceError as exc:
        logger.error("start_interview failed: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return StartInterviewResponse(
        interview_id=interview.id,
        status=interview.status,
        first_question=QuestionOut.model_validate(question),
    )


@router.post("/answer", response_model=SubmitAnswerResponse)
async def submit_answer(req: SubmitAnswerRequest, db: Session = Depends(get_db)) -> SubmitAnswerResponse:
    try:
        result = await interview_engine.submit_answer(db, req.interview_id, req.question_id, req.answer_text)
    except interview_engine.InterviewEngineError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except LLMServiceError as exc:
        logger.error("submit_answer failed: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    answer = result["answer"]
    interview = result["interview"]
    next_question = result["next_question"]

    scores = {k: v for k, v in answer.scores.items() if k != "_topic"}

    return SubmitAnswerResponse(
        evaluation=AnswerScores(**scores),
        evaluation_reasoning=answer.reasoning,
        interview_status=interview.status,
        next_question=QuestionOut.model_validate(next_question) if next_question else None,
    )


@router.post("/end", response_model=EndInterviewResponse)
async def end_interview(req: EndInterviewRequest, db: Session = Depends(get_db)) -> EndInterviewResponse:
    try:
        interview = await interview_engine.end_interview(db, req.interview_id)
    except interview_engine.InterviewEngineError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except LLMServiceError as exc:
        logger.error("end_interview report generation failed: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return EndInterviewResponse(interview_id=interview.id, status=interview.status, report_ready=True)


@router.get("/report/{interview_id}", response_model=ReportOut)
async def get_report(interview_id: str, db: Session = Depends(get_db)) -> ReportOut:
    interview = db.get(Interview, interview_id)
    if interview is None:
        raise HTTPException(status_code=404, detail=f"Interview {interview_id} not found")

    report = db.query(Report).filter(Report.interview_id == interview_id).one_or_none()
    if report is None:
        if interview.status == "in_progress":
            raise HTTPException(status_code=409, detail="Interview is still in progress; call /end first")
        try:
            report = await report_service.generate_report(db, interview)
        except LLMServiceError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    questions = sorted(interview.questions, key=lambda q: q.order_index)
    transcript = []
    for q in questions:
        if q.answer is None:
            continue
        scores = {k: v for k, v in q.answer.scores.items() if k != "_topic"}
        transcript.append(
            TranscriptEntry(
                question=q.text,
                category=q.category,
                is_followup=q.is_followup,
                answer=q.answer.text,
                scores=AnswerScores(**scores),
                reasoning=q.answer.reasoning,
            )
        )

    return ReportOut(
        interview_id=interview.id,
        overall_score=report.overall_score,
        radar_data=report.radar_data,
        strengths=report.strengths,
        weaknesses=report.weaknesses,
        summary=report.summary,
        learning_roadmap=report.learning_roadmap,
        recommended_leetcode_topics=report.recommended_leetcode_topics,
        recommended_resources=report.recommended_resources,
        transcript=transcript,
        created_at=report.created_at,
    )
