from sqlalchemy.orm import Session

from app.models.interview import Answer, Interview, Question, Report
from app.prompts.common import build_report_prompt
from app.services.llm_service import LLMServiceError, generate_json
from app.utils.logging import get_logger

logger = get_logger(__name__)

_DIMENSIONS = [
    "technical_knowledge",
    "communication",
    "confidence",
    "problem_solving",
    "accuracy",
    "depth",
    "clarity",
    "vocabulary",
]


async def generate_report(db: Session, interview: Interview) -> Report:
    existing = db.query(Report).filter(Report.interview_id == interview.id).one_or_none()
    if existing is not None:
        return existing

    answered: list[tuple[Question, Answer]] = (
        db.query(Question, Answer)
        .join(Answer, Answer.question_id == Question.id)
        .filter(Question.interview_id == interview.id)
        .order_by(Question.order_index)
        .all()
    )

    if not answered:
        report = Report(
            interview_id=interview.id,
            overall_score=0.0,
            radar_data={dim: 0.0 for dim in _DIMENSIONS},
            strengths=[],
            weaknesses=[],
            summary="Interview ended before any answers were recorded.",
        )
        db.add(report)
        db.commit()
        db.refresh(report)
        return report

    radar_data = {}
    for dim in _DIMENSIONS:
        values = [a.scores.get(dim, 0.0) for _, a in answered]
        radar_data[dim] = sum(values) / len(values)

    overall_score = sum(a.scores.get("overall", 0.0) for _, a in answered) / len(answered)

    transcript = [
        {
            "question": q.text,
            "category": q.category,
            "answer": a.text,
            "overall": a.scores.get("overall", 0.0),
        }
        for q, a in answered
    ]

    strengths: list[str] = []
    weaknesses: list[str] = []
    summary = ""
    learning_roadmap: list[str] = []
    recommended_leetcode_topics: list[str] = []
    recommended_resources: list[str] = []
    try:
        prompt = build_report_prompt(interview.interview_type, transcript, radar_data)
        result = await generate_json(prompt, temperature=0.5)
        strengths = [str(s) for s in result.get("strengths", [])][:6]
        weaknesses = [str(w) for w in result.get("weaknesses", [])][:6]
        summary = str(result.get("summary", ""))
        learning_roadmap = [str(s) for s in result.get("learning_roadmap", [])][:6]
        recommended_leetcode_topics = [str(s) for s in result.get("recommended_leetcode_topics", [])][:6]
        recommended_resources = [str(s) for s in result.get("recommended_resources", [])][:6]
    except LLMServiceError as exc:
        logger.warning("Report narrative generation failed, falling back to score-based summary: %s", exc)
        ranked = sorted(radar_data.items(), key=lambda kv: kv[1], reverse=True)
        strengths = [f"{dim.replace('_', ' ').title()} ({score:.0f}/100)" for dim, score in ranked[:2]]
        weaknesses = [f"{dim.replace('_', ' ').title()} ({score:.0f}/100)" for dim, score in ranked[-2:]]
        summary = f"Candidate completed {len(answered)} question(s) with an overall score of {overall_score:.0f}/100."
        learning_roadmap = [f"Deepen {dim.replace('_', ' ')}" for dim, _ in ranked[-3:]]

    report = Report(
        interview_id=interview.id,
        overall_score=overall_score,
        radar_data=radar_data,
        strengths=strengths,
        weaknesses=weaknesses,
        summary=summary,
        learning_roadmap=learning_roadmap,
        recommended_leetcode_topics=recommended_leetcode_topics,
        recommended_resources=recommended_resources,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report
