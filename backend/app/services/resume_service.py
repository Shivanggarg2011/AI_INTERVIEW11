from app.prompts.resume import build_jd_extraction_prompt, build_resume_extraction_prompt
from app.services.llm_service import generate_json
from app.utils.logging import get_logger

logger = get_logger(__name__)

_MAX_CHARS_FOR_LLM = 8000

_EMPTY_RESUME_DATA = {
    "projects": [],
    "skills": [],
    "education": [],
    "experience": [],
    "certifications": [],
    "achievements": [],
}

_EMPTY_JD_DATA = {
    "role_title": "",
    "seniority": "unspecified",
    "required_skills": [],
    "responsibilities": [],
    "keywords": [],
}


class ResumeServiceError(Exception):
    pass


def extract_pdf_text(file_bytes: bytes) -> str:
    try:
        import fitz  # PyMuPDF
    except ImportError as exc:
        raise ResumeServiceError("PyMuPDF is not installed") from exc

    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        try:
            text = "\n".join(page.get_text() for page in doc)
        finally:
            doc.close()
    except Exception as exc:
        raise ResumeServiceError(f"Failed to parse PDF: {exc}") from exc

    text = text.strip()
    if not text:
        raise ResumeServiceError("No extractable text found in PDF (it may be a scanned image)")
    return text


async def extract_resume_info(raw_text: str) -> dict:
    prompt = build_resume_extraction_prompt(raw_text[:_MAX_CHARS_FOR_LLM])
    data = await generate_json(prompt, temperature=0.2)
    return {**_EMPTY_RESUME_DATA, **{k: v for k, v in data.items() if k in _EMPTY_RESUME_DATA}}


async def extract_job_description_info(raw_text: str) -> dict:
    prompt = build_jd_extraction_prompt(raw_text[:_MAX_CHARS_FOR_LLM])
    data = await generate_json(prompt, temperature=0.2)
    return {**_EMPTY_JD_DATA, **{k: v for k, v in data.items() if k in _EMPTY_JD_DATA}}
