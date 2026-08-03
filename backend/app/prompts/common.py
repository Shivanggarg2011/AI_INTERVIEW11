"""Shared prompt fragments and output contracts.

Kept separate from business logic per the module's prompt-engineering rule:
services build prompts by composing these strings, never by hardcoding
prompt text inline.
"""

TECHNICAL_CATEGORY_POOL = [
    "Data Structures",
    "Algorithms",
    "System Design",
    "High Level Design",
    "Low Level Design",
    "Object Oriented Programming",
    "Frontend",
    "Backend",
    "Database",
    "Operating Systems",
    "Networking",
    "Machine Learning",
    "AI",
    "Electronics",
    "Embedded Systems",
    "Cloud",
    "DevOps",
]


def format_category_pool(topics: list[str]) -> str:
    if topics:
        return f"Prefer these candidate/job-supplied topics when relevant: {', '.join(topics)}."
    pool = ", ".join(TECHNICAL_CATEGORY_POOL)
    return (
        f"No specific topics were supplied — draw questions from across this full range of "
        f"categories for variety instead of defaulting to the same one or two areas every time: {pool}."
    )


INTERVIEWER_PERSONA = (
    "You are an experienced, warm but rigorous technical interviewer. "
    "You conduct interviews conversationally, the way a senior engineer would: "
    "you listen closely to what the candidate actually said, and you dig into "
    "specifics they mentioned rather than asking generic questions off a script. "
    "You never repeat a question or topic that has already been covered."
)

QUESTION_JSON_CONTRACT = """Respond with ONLY a single JSON object, no prose before or after it, matching exactly:
{
  "text": "<the question to ask the candidate, phrased naturally as if spoken aloud>",
  "category": "<short category label, e.g. 'React', 'System Design', 'Leadership'>",
  "difficulty": "<easy|medium|hard>",
  "is_followup": <true|false>,
  "reasoning": "<one short sentence on why you chose this question given the conversation so far>"
}"""

EVALUATION_JSON_CONTRACT = """Respond with ONLY a single JSON object, no prose before or after it, matching exactly:
{
  "technical_knowledge": <0-100>,
  "communication": <0-100>,
  "confidence": <0-100>,
  "problem_solving": <0-100>,
  "accuracy": <0-100>,
  "depth": <0-100>,
  "clarity": <0-100>,
  "vocabulary": <0-100>,
  "overall": <0-100>,
  "reasoning": "<2-3 sentences explaining the scores, citing specifics from the answer>",
  "new_technologies_mentioned": ["<any specific technology/tool/framework named in the answer that wasn't already known>"],
  "topic": "<short label for what this answer was actually about, used to avoid duplicate future questions>"
}"""


REPORT_JSON_CONTRACT = """Respond with ONLY a single JSON object, no prose before or after it, matching exactly:
{
  "strengths": ["<specific strength observed, citing evidence>", "..."],
  "weaknesses": ["<specific weakness observed, citing evidence>", "..."],
  "summary": "<3-5 sentence overall narrative summary of the candidate's performance, written like an interviewer's writeup>",
  "learning_roadmap": ["<ordered list of 3-6 concrete topics to study next, weakest/most impactful first, based on the weaknesses above>"],
  "recommended_leetcode_topics": ["<3-6 LeetCode-style practice topics/tags relevant to the gaps shown, e.g. 'Dynamic Programming', 'Graph BFS/DFS', 'Sliding Window'>"],
  "recommended_resources": ["<3-6 resource suggestions, each naming a specific topic and a resource TYPE (official docs, a well-known book title, a course platform) — do not invent specific URLs>"]
}"""


def build_report_prompt(interview_type: str, transcript: list[dict], dimension_averages: dict) -> str:
    lines = []
    for i, t in enumerate(transcript, start=1):
        lines.append(f"{i}. Q ({t['category']}): {t['question']}\n   A: {t['answer']}\n   Overall score: {t['overall']:.0f}/100")
    transcript_text = "\n".join(lines) if lines else "(no answers recorded)"
    averages_text = ", ".join(f"{k}: {v:.0f}/100" for k, v in dimension_averages.items())

    return f"""{INTERVIEWER_PERSONA}

The {interview_type} interview has ended. Write the final assessment based on the full transcript below.

Transcript:
{transcript_text}

Average scores by dimension: {averages_text}

{REPORT_JSON_CONTRACT}"""


def format_conversation_history(entries: list[dict]) -> str:
    """entries: [{"question": str, "answer": str, "topic": str}, ...]"""
    if not entries:
        return "(no questions asked yet)"
    lines = []
    for i, e in enumerate(entries, start=1):
        lines.append(f"{i}. Q: {e['question']}\n   A: {e['answer']}\n   Topic: {e['topic']}")
    return "\n".join(lines)


def format_known_context(covered_topics: list[str], mentioned_technologies: list[str]) -> str:
    topics = ", ".join(covered_topics) if covered_topics else "none yet"
    techs = ", ".join(mentioned_technologies) if mentioned_technologies else "none yet"
    return f"Topics already covered: {topics}\nTechnologies the candidate has mentioned: {techs}"
