from app.prompts import behavioral, technical
from app.services.llm_service import generate_json
from app.utils.logging import get_logger

logger = get_logger(__name__)

_SCORE_KEYS = [
    "technical_knowledge",
    "communication",
    "confidence",
    "problem_solving",
    "accuracy",
    "depth",
    "clarity",
    "vocabulary",
    "overall",
]


def _module_for(question_type: str):
    return behavioral if question_type == "behavioral" else technical


async def evaluate_answer(question_type: str, question_text: str, answer_text: str) -> dict:
    """Returns a dict with the 8 rubric scores + overall + reasoning + topic + new_technologies_mentioned."""
    module = _module_for(question_type)
    prompt = module.build_evaluation_prompt(question_text, answer_text)
    result = await generate_json(prompt, temperature=0.3)

    scores = {}
    for key in _SCORE_KEYS:
        value = result.get(key, 50)
        try:
            scores[key] = max(0.0, min(100.0, float(value)))
        except (TypeError, ValueError):
            scores[key] = 50.0

    return {
        "scores": scores,
        "reasoning": str(result.get("reasoning", "")),
        "topic": str(result.get("topic", question_text[:60])),
        "new_technologies_mentioned": [
            str(t) for t in result.get("new_technologies_mentioned", []) if isinstance(t, (str, int, float))
        ],
    }
