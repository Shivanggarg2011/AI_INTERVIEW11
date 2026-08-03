RESUME_EXTRACTION_JSON_CONTRACT = """Respond with ONLY a single JSON object, no prose before or after it, matching exactly:
{
  "projects": [{"name": "...", "description": "...", "technologies": ["..."]}],
  "skills": ["..."],
  "education": [{"institution": "...", "degree": "...", "years": "..."}],
  "experience": [{"company": "...", "role": "...", "duration": "...", "highlights": ["..."]}],
  "certifications": ["..."],
  "achievements": ["..."]
}
Extract only what's actually present in the text — use an empty array for any section not found.
Do not invent details."""

JD_EXTRACTION_JSON_CONTRACT = """Respond with ONLY a single JSON object, no prose before or after it, matching exactly:
{
  "role_title": "<job title>",
  "seniority": "<junior|mid|senior|staff|lead|unspecified>",
  "required_skills": ["..."],
  "responsibilities": ["..."],
  "keywords": ["<notable technologies, methodologies, or domain terms>"]
}
Extract only what's actually present in the text — use an empty array/string for anything not found."""


def build_resume_extraction_prompt(raw_text: str) -> str:
    return f"""You are extracting structured data from a candidate's resume for an interview
preparation system. Read the resume text below and extract projects, skills, education,
work experience, certifications, and achievements.

Resume text:
---
{raw_text}
---

{RESUME_EXTRACTION_JSON_CONTRACT}"""


def build_jd_extraction_prompt(raw_text: str) -> str:
    return f"""You are extracting structured data from a job description for an interview
preparation system.

Job description text:
---
{raw_text}
---

{JD_EXTRACTION_JSON_CONTRACT}"""


def format_resume_summary(extracted: dict) -> str:
    if not extracted:
        return ""
    parts = []
    if extracted.get("skills"):
        parts.append(f"Skills: {', '.join(extracted['skills'][:15])}")
    if extracted.get("projects"):
        proj_lines = [
            f"- {p.get('name', 'Unnamed')}: {p.get('description', '')} (tech: {', '.join(p.get('technologies', []))})"
            for p in extracted["projects"][:5]
        ]
        parts.append("Projects:\n" + "\n".join(proj_lines))
    if extracted.get("experience"):
        exp_lines = [
            f"- {e.get('role', '')} at {e.get('company', '')} ({e.get('duration', '')})"
            for e in extracted["experience"][:5]
        ]
        parts.append("Experience:\n" + "\n".join(exp_lines))
    if extracted.get("certifications"):
        parts.append(f"Certifications: {', '.join(extracted['certifications'][:10])}")
    if not parts:
        return ""
    return "Candidate's resume summary (use this to ask specific, personalized questions):\n" + "\n".join(parts)


def format_jd_summary(extracted: dict) -> str:
    if not extracted:
        return ""
    parts = []
    if extracted.get("role_title"):
        parts.append(f"Role: {extracted['role_title']} ({extracted.get('seniority', 'unspecified')} level)")
    if extracted.get("required_skills"):
        parts.append(f"Required skills: {', '.join(extracted['required_skills'][:15])}")
    if extracted.get("responsibilities"):
        parts.append(f"Responsibilities: {', '.join(extracted['responsibilities'][:10])}")
    if not parts:
        return ""
    return "Target job description summary (use this to tailor question difficulty and focus):\n" + "\n".join(parts)
