from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.coding import CodingProblem
from app.schemas.coding import (
    AIEvaluationOut,
    GenerateProblemRequest,
    ProblemOut,
    SubmissionOut,
    SubmitCodeRequest,
    TestResultOut,
    VisibleTestCase,
)
from app.services import coding_service
from app.services.judge0_service import Judge0ServiceError
from app.services.llm_service import LLMServiceError
from app.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/ai-interview/coding", tags=["ai-interview-coding"])


def _problem_out(problem: CodingProblem) -> ProblemOut:
    visible = [VisibleTestCase(**c) for c in problem.test_cases if not c.get("is_hidden")]
    return ProblemOut(
        id=problem.id,
        title=problem.title,
        description=problem.description,
        category=problem.category,
        difficulty=problem.difficulty,
        languages=problem.languages,
        starter_code=problem.starter_code,
        visible_test_cases=visible,
        created_at=problem.created_at,
    )


@router.post("/problem", response_model=ProblemOut)
async def generate_problem(req: GenerateProblemRequest, db: Session = Depends(get_db)) -> ProblemOut:
    try:
        problem = await coding_service.generate_problem(db, req.category, req.difficulty, req.topics, req.interview_id)
    except LLMServiceError as exc:
        logger.error("generate_problem failed: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except coding_service.CodingServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return _problem_out(problem)


@router.get("/problem/{problem_id}", response_model=ProblemOut)
async def get_problem(problem_id: str, db: Session = Depends(get_db)) -> ProblemOut:
    problem = db.get(CodingProblem, problem_id)
    if problem is None:
        raise HTTPException(status_code=404, detail=f"Coding problem {problem_id} not found")
    return _problem_out(problem)


@router.post("/submit", response_model=SubmissionOut)
async def submit_code(req: SubmitCodeRequest, db: Session = Depends(get_db)) -> SubmissionOut:
    try:
        submission = await coding_service.submit_solution(db, req.problem_id, req.language, req.source_code)
    except coding_service.CodingServiceError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Judge0ServiceError as exc:
        logger.error("submit_code failed: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    test_results = [
        TestResultOut(
            is_hidden=r["is_hidden"],
            passed=r["passed"],
            status_description=r["status_description"],
            actual_output=r.get("actual_output"),
            stderr=r.get("stderr"),
            time_seconds=r.get("time_seconds"),
        )
        for r in submission.test_results
    ]

    return SubmissionOut(
        id=submission.id,
        problem_id=submission.problem_id,
        language=submission.language,
        status=submission.status,
        passed_count=submission.passed_count,
        total_count=submission.total_count,
        test_results=test_results,
        ai_evaluation=AIEvaluationOut(**submission.ai_evaluation) if submission.ai_evaluation else AIEvaluationOut(),
        created_at=submission.created_at,
    )
