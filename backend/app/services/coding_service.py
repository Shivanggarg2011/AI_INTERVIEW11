from sqlalchemy.orm import Session

from app.models.coding import CodingProblem, CodingSubmission
from app.prompts.coding import SUPPORTED_LANGUAGES, build_evaluation_prompt, build_problem_generation_prompt
from app.services import judge0_service
from app.services.llm_service import generate_json
from app.utils.logging import get_logger

logger = get_logger(__name__)


class CodingServiceError(Exception):
    pass


def _sanitize_test_cases(raw_cases: list) -> list[dict]:
    cases = []
    for c in raw_cases:
        if not isinstance(c, dict) or "input" not in c or "expected_output" not in c:
            continue
        cases.append(
            {
                "input": str(c["input"]),
                "expected_output": str(c["expected_output"]),
                "is_hidden": bool(c.get("is_hidden", False)),
            }
        )
    if not cases:
        raise CodingServiceError("LLM did not return any usable test cases")
    if not any(not c["is_hidden"] for c in cases):
        cases[0]["is_hidden"] = False
    if not any(c["is_hidden"] for c in cases):
        cases[-1]["is_hidden"] = True
    return cases


async def generate_problem(
    db: Session, category: str, difficulty: str, topics: list[str], interview_id: str | None = None
) -> CodingProblem:
    prompt = build_problem_generation_prompt(category, difficulty, topics)
    data = await generate_json(prompt, temperature=0.7)

    starter_code = data.get("starter_code", {})
    if not isinstance(starter_code, dict):
        starter_code = {}
    starter_code = {lang: str(code) for lang, code in starter_code.items() if lang in SUPPORTED_LANGUAGES}

    problem = CodingProblem(
        interview_id=interview_id,
        title=str(data.get("title", "Coding Problem")),
        description=str(data.get("description", "")),
        category=category,
        difficulty=difficulty,
        languages=list(starter_code.keys()) or SUPPORTED_LANGUAGES,
        starter_code=starter_code,
        test_cases=_sanitize_test_cases(data.get("test_cases", [])),
    )
    db.add(problem)
    db.commit()
    db.refresh(problem)
    return problem


async def submit_solution(db: Session, problem_id: str, language: str, source_code: str) -> CodingSubmission:
    problem = db.get(CodingProblem, problem_id)
    if problem is None:
        raise CodingServiceError(f"Coding problem {problem_id} not found")
    if language not in SUPPORTED_LANGUAGES:
        raise CodingServiceError(f"Unsupported language: {language}")

    results = await judge0_service.run_test_cases(language, source_code, problem.test_cases)

    passed_count = sum(1 for r in results if r["passed"])
    total_count = len(results)

    if any(r["compile_output"] for r in results):
        status = "error"
    elif passed_count == total_count:
        status = "passed"
    elif passed_count == 0:
        status = "failed"
    else:
        status = "partial"

    failed_summaries = [
        f"{'Hidden' if r['is_hidden'] else 'Visible'} case: expected vs actual differ "
        f"(status: {r['status_description']}){' — ' + r['stderr'][:200] if r['stderr'] else ''}"
        for r in results
        if not r["passed"]
    ]

    ai_evaluation: dict = {}
    try:
        eval_prompt = build_evaluation_prompt(
            problem.description, language, source_code, passed_count, total_count, failed_summaries
        )
        ai_evaluation = await generate_json(eval_prompt, temperature=0.4)
    except Exception as exc:  # LLM evaluation is best-effort; test results are the source of truth
        logger.warning("AI code evaluation failed, continuing with test results only: %s", exc)

    submission = CodingSubmission(
        problem_id=problem.id,
        language=language,
        source_code=source_code,
        status=status,
        test_results=results,
        passed_count=passed_count,
        total_count=total_count,
        ai_evaluation=ai_evaluation,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)
    return submission
