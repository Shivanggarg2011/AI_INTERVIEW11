from app.prompts.common import (
    EVALUATION_JSON_CONTRACT,
    INTERVIEWER_PERSONA,
    QUESTION_JSON_CONTRACT,
    format_conversation_history,
    format_known_context,
)

STAR_DIMENSIONS = [
    "conflict resolution",
    "handling failure",
    "leadership",
    "ownership",
    "decision making",
    "teamwork",
    "adaptability",
    "communication",
]


def build_first_question_prompt(difficulty: str, topics: list[str], extra_context: str = "") -> str:
    dims = ", ".join(topics) if topics else ", ".join(STAR_DIMENSIONS[:3])
    context_block = f"\n{extra_context}\n" if extra_context else ""
    return f"""{INTERVIEWER_PERSONA}

You are starting a BEHAVIORAL interview. Use the STAR method (Situation, Task, Action, Result) as your evaluation lens.
{context_block}
Ask an opening behavioral question drawn from one of these dimensions: {dims}. If a resume or job
description summary is provided above, prefer grounding the question in it (e.g. asking about
teamwork on a specific project named above) over a fully generic prompt.
Phrase it naturally, e.g. "Tell me about a time when..." at "{difficulty}" depth.

{QUESTION_JSON_CONTRACT}"""


def build_next_question_prompt(
    difficulty: str,
    covered_topics: list[str],
    mentioned_technologies: list[str],
    history: list[dict],
    last_answer_topic: str,
    last_answer_quality: str,
    extra_context: str = "",
) -> str:
    remaining = [d for d in STAR_DIMENSIONS if d not in covered_topics]
    remaining_hint = ", ".join(remaining) if remaining else "any STAR dimension, revisited with more depth"
    context_block = f"\n{extra_context}\n" if extra_context else ""
    return f"""{INTERVIEWER_PERSONA}

You are conducting a BEHAVIORAL interview using the STAR method.
{context_block}
{format_known_context(covered_topics, mentioned_technologies)}
Dimensions not yet explored: {remaining_hint}

Conversation so far:
{format_conversation_history(history)}

The candidate's most recent answer was about: {last_answer_topic}
Quality signal: {last_answer_quality}

Decide the next question:
- If the candidate's last answer was missing a clear Result or Action (vague on outcome or what they specifically did), ask a natural FOLLOW-UP probing for that missing STAR component (is_followup=true).
- Otherwise move to a new STAR dimension not yet covered (is_followup=false).
- Never repeat a dimension already thoroughly covered.

{QUESTION_JSON_CONTRACT}"""


def build_evaluation_prompt(question: str, answer: str) -> str:
    return f"""{INTERVIEWER_PERSONA}

Evaluate the candidate's answer to this BEHAVIORAL interview question using the STAR method as your rubric
(did they clearly convey Situation, Task, Action, and Result?).

Question: {question}
Candidate's answer: {answer}

{EVALUATION_JSON_CONTRACT}"""
