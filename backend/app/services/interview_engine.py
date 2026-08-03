import random
from datetime import datetime

from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.interview import Answer, Interview, Question
from app.models.resume import JobDescription, Resume
from app.prompts import behavioral, technical
from app.prompts.resume import format_jd_summary, format_resume_summary
from app.services.evaluation_service import evaluate_answer
from app.services.llm_service import generate_json
from app.services.report_service import generate_report
from app.utils.logging import get_logger

logger = get_logger(__name__)


class InterviewEngineError(Exception):
    pass


_DIFFICULTY_LEVELS = ["easy", "medium", "hard"]


def _module_for(question_type: str):
    return behavioral if question_type == "behavioral" else technical


def _rolling_average_overall(interview: Interview, window: int = 3) -> float:
    """Average 'overall' score across the last `window` answered questions, so a
    single unusually strong/weak answer doesn't whipsaw the difficulty."""
    answered = [q for q in sorted(interview.questions, key=lambda x: x.order_index) if q.answer is not None]
    recent = answered[-window:]
    if not recent:
        return 50.0
    return sum(q.answer.scores.get("overall", 50.0) for q in recent) / len(recent)


def _step_difficulty(current: str, avg_overall: float) -> str:
    """Move at most one level at a time (easy<->medium<->hard) based on the rolling
    average, instead of jumping straight to hard/easy off a single answer."""
    idx = _DIFFICULTY_LEVELS.index(current) if current in _DIFFICULTY_LEVELS else 1
    if avg_overall >= 75 and idx < len(_DIFFICULTY_LEVELS) - 1:
        idx += 1
    elif avg_overall < 45 and idx > 0:
        idx -= 1
    return _DIFFICULTY_LEVELS[idx]


def _question_type_for(interview: Interview, order_index: int) -> str:
    if interview.interview_type == "mixed":
        return "technical" if order_index % 2 == 1 else "behavioral"
    return interview.interview_type


def _build_extra_context(db: Session, interview: Interview) -> str:
    parts = []
    if interview.resume_id:
        resume = db.get(Resume, interview.resume_id)
        if resume:
            parts.append(format_resume_summary(resume.extracted_data))
    if interview.job_description_id:
        jd = db.get(JobDescription, interview.job_description_id)
        if jd:
            parts.append(format_jd_summary(jd.extracted_data))
    return "\n\n".join(p for p in parts if p)


def _build_history(interview: Interview) -> list[dict]:
    history = []
    for q in sorted(interview.questions, key=lambda x: x.order_index):
        if q.answer is not None:
            history.append({
                "question": q.text,
                "answer": q.answer.text,
                "topic": q.answer.scores.get("_topic", q.category) if isinstance(q.answer.scores, dict) else q.category,
            })
    return history


async def start_interview(
    db: Session,
    interview_type: str,
    difficulty: str,
    duration_minutes: int,
    topics: list[str],
    resume_id: str | None = None,
    job_description_id: str | None = None,
) -> tuple[Interview, Question]:
    interview = Interview(
        interview_type=interview_type,
        difficulty=difficulty,
        duration_minutes=duration_minutes,
        status="in_progress",
        covered_topics=[],
        mentioned_technologies=[],
        question_count=0,
        resume_id=resume_id,
        job_description_id=job_description_id,
    )
    db.add(interview)
    db.flush()

    first_type = interview_type
    if interview_type == "mixed":
        first_type = random.choice(["technical", "behavioral"])
    module = _module_for(first_type)

    extra_context = _build_extra_context(db, interview)
    effective_difficulty = "medium" if difficulty == "adaptive" else difficulty
    data = await generate_json(module.build_first_question_prompt(effective_difficulty, topics, extra_context))

    question = Question(
        interview_id=interview.id,
        text=str(data.get("text", "Tell me about a recent project you worked on.")),
        category=str(data.get("category", first_type)),
        difficulty=str(data.get("difficulty", effective_difficulty)),
        is_followup=False,
        order_index=1,
    )
    db.add(question)
    interview.question_count = 1
    db.commit()
    db.refresh(interview)
    db.refresh(question)
    return interview, question


async def submit_answer(db: Session, interview_id: str, question_id: str, answer_text: str) -> dict:
    interview = db.get(Interview, interview_id)
    if interview is None:
        raise InterviewEngineError(f"Interview {interview_id} not found")
    if interview.status != "in_progress":
        raise InterviewEngineError(f"Interview {interview_id} is not in progress")

    question = db.get(Question, question_id)
    if question is None or question.interview_id != interview_id:
        raise InterviewEngineError(f"Question {question_id} not found on interview {interview_id}")
    if question.answer is not None:
        raise InterviewEngineError(f"Question {question_id} already has an answer")

    question_type = _question_type_for(interview, question.order_index)
    evaluation = await evaluate_answer(question_type, question.text, answer_text)

    scores_with_topic = dict(evaluation["scores"])
    scores_with_topic["_topic"] = evaluation["topic"]

    answer = Answer(
        question_id=question.id,
        interview_id=interview.id,
        text=answer_text,
        scores=scores_with_topic,
        reasoning=evaluation["reasoning"],
    )
    db.add(answer)

    if evaluation["topic"] and evaluation["topic"] not in interview.covered_topics:
        interview.covered_topics = [*interview.covered_topics, evaluation["topic"]]
    new_techs = [t for t in evaluation["new_technologies_mentioned"] if t not in interview.mentioned_technologies]
    if new_techs:
        interview.mentioned_technologies = [*interview.mentioned_technologies, *new_techs]

    db.flush()

    settings = get_settings()
    elapsed_minutes = (datetime.utcnow() - interview.created_at).total_seconds() / 60.0
    reached_limit = (
        interview.question_count >= settings.max_questions_per_interview
        or elapsed_minutes >= interview.duration_minutes
    )

    next_question = None
    if reached_limit:
        interview.status = "completed"
        interview.ended_at = datetime.utcnow()
        db.commit()
        await generate_report(db, interview)
    else:
        next_type = _question_type_for(interview, question.order_index + 1)
        module = _module_for(next_type)
        effective_difficulty = "medium" if interview.difficulty == "adaptive" else interview.difficulty
        if interview.difficulty == "adaptive":
            avg_overall = _rolling_average_overall(interview, window=3)
            current_level = question.difficulty if question.difficulty in _DIFFICULTY_LEVELS else "medium"
            effective_difficulty = _step_difficulty(current_level, avg_overall)

        history = _build_history(interview)
        quality = f"{'strong' if evaluation['scores']['overall'] >= 65 else 'weak'} (score {evaluation['scores']['overall']:.0f}/100)"
        extra_context = _build_extra_context(db, interview)
        prompt = module.build_next_question_prompt(
            effective_difficulty,
            interview.covered_topics,
            interview.mentioned_technologies,
            history,
            evaluation["topic"],
            quality,
            extra_context,
        )
        data = await generate_json(prompt)
        next_question = Question(
            interview_id=interview.id,
            text=str(data.get("text", "Let's move on to another topic.")),
            category=str(data.get("category", next_type)),
            difficulty=str(data.get("difficulty", effective_difficulty)),
            is_followup=bool(data.get("is_followup", False)),
            parent_question_id=question.id if data.get("is_followup") else None,
            order_index=question.order_index + 1,
        )
        db.add(next_question)
        interview.question_count += 1
        db.commit()
        db.refresh(next_question)

    db.refresh(answer)
    db.refresh(interview)

    return {
        "answer": answer,
        "interview": interview,
        "next_question": next_question,
    }


async def end_interview(db: Session, interview_id: str) -> Interview:
    interview = db.get(Interview, interview_id)
    if interview is None:
        raise InterviewEngineError(f"Interview {interview_id} not found")
    if interview.status == "in_progress":
        interview.status = "completed"
        interview.ended_at = datetime.utcnow()
        db.commit()
        db.refresh(interview)
    await generate_report(db, interview)
    return interview
