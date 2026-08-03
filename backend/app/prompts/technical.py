from app.prompts.common import (
    EVALUATION_JSON_CONTRACT,
    INTERVIEWER_PERSONA,
    QUESTION_JSON_CONTRACT,
    format_category_pool,
    format_conversation_history,
    format_known_context,
)


def build_first_question_prompt(difficulty: str, topics: list[str], extra_context: str = "") -> str:
    if extra_context:
        context_block = f"\n{extra_context}\n"
        grounding_instruction = (
            "Ask a single strong opening technical question. Prefer asking about a specific "
            "project or technology named in the resume/job description summary above over a "
            'generic question — e.g. "I see you worked on X using Y, tell me more about that." '
            "Only reference details that actually appear above; do not invent projects or experience."
        )
    else:
        context_block = ""
        grounding_instruction = (
            "No resume or job description was supplied. Ask a single strong opening technical "
            "question about a general concept or scenario in the chosen category — do NOT claim "
            'to have "noticed" or "seen" anything about the candidate\'s background, since none was given.'
        )
    return f"""{INTERVIEWER_PERSONA}

You are starting a TECHNICAL interview at "{difficulty}" difficulty. {format_category_pool(topics)}
{context_block}
{grounding_instruction}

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
    context_block = f"\n{extra_context}\n" if extra_context else ""
    return f"""{INTERVIEWER_PERSONA}

You are conducting a TECHNICAL interview at "{difficulty}" difficulty.
{context_block}
{format_known_context(covered_topics, mentioned_technologies)}

Conversation so far:
{format_conversation_history(history)}

The candidate's most recent answer was about: {last_answer_topic}
Quality signal for that answer: {last_answer_quality}

Decide the next question:
- If the last answer mentioned a specific technology, decision, or trade-off worth probing deeper (e.g. they named a library, pattern, or architecture choice), ask a natural FOLLOW-UP question that digs into that specific detail (set is_followup=true). Example: if they mention Redux, ask why Redux over Context API; if they mention a scaling number, ask how the architecture would handle 10x that.
- Otherwise, move to a NEW technical topic not yet covered (set is_followup=false). {format_category_pool([])}
- Never repeat a topic already covered.
- If the last answer was strong, you may increase difficulty slightly; if weak, ease off.

{QUESTION_JSON_CONTRACT}"""


def build_evaluation_prompt(question: str, answer: str) -> str:
    return f"""{INTERVIEWER_PERSONA}

Evaluate the candidate's answer to this TECHNICAL interview question.

Question: {question}
Candidate's answer: {answer}

Score rigorously but fairly across all dimensions based only on what was actually said.

{EVALUATION_JSON_CONTRACT}"""
