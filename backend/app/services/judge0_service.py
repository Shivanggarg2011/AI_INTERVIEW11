import asyncio

import httpx

from app.config import get_settings
from app.utils.logging import get_logger

logger = get_logger(__name__)

# Standard Judge0 CE language ids (stable across the official self-hosted CE image
# and the RapidAPI-hosted Judge0 CE, which mirrors the same language list).
LANGUAGE_IDS = {
    "python": 71,  # Python 3.8.1
    "javascript": 63,  # Node.js 12.14.0
    "java": 62,  # OpenJDK 13.0.1
    "cpp": 54,  # C++ (GCC 9.2.0)
    "go": 60,  # Go 1.13.5
    "rust": 73,  # Rust 1.40.0
}

# Judge0 status ids: 1=In Queue, 2=Processing, 3=Accepted, 4=Wrong Answer,
# 5-12 various runtime/compile errors, 13=Internal Error, 14=Exec Format Error.
_ACCEPTED_STATUS_ID = 3


class Judge0ServiceError(Exception):
    pass


def _headers() -> dict:
    settings = get_settings()
    headers = {"Content-Type": "application/json"}
    if settings.judge0_api_key:
        headers["X-RapidAPI-Key"] = settings.judge0_api_key
    if settings.judge0_api_host:
        headers["X-RapidAPI-Host"] = settings.judge0_api_host
    return headers


async def run_single(language: str, source_code: str, stdin: str) -> dict:
    """Submit one (language, source_code, stdin) to Judge0 and return the raw result."""
    settings = get_settings()
    language_id = LANGUAGE_IDS.get(language)
    if language_id is None:
        raise Judge0ServiceError(f"Unsupported language for execution: {language}")

    url = f"{settings.judge0_base_url.rstrip('/')}/submissions"
    payload = {
        "source_code": source_code,
        "language_id": language_id,
        "stdin": stdin,
    }

    try:
        async with httpx.AsyncClient(timeout=settings.judge0_request_timeout_seconds) as client:
            response = await client.post(
                url,
                params={"base64_encoded": "false", "wait": "true"},
                json=payload,
                headers=_headers(),
            )
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError as exc:
        logger.error("Judge0 request failed: %s", exc)
        raise Judge0ServiceError(f"Could not reach Judge0 at {settings.judge0_base_url}: {exc}") from exc


def _normalize(raw: dict, expected_output: str | None) -> dict:
    status = raw.get("status", {})
    stdout = (raw.get("stdout") or "").rstrip("\n")
    expected = (expected_output or "").rstrip("\n") if expected_output is not None else None

    passed = status.get("id") == _ACCEPTED_STATUS_ID and (expected is None or stdout == expected)

    return {
        "passed": passed,
        "status_description": status.get("description", "Unknown"),
        "actual_output": stdout,
        "stderr": raw.get("stderr") or "",
        "compile_output": raw.get("compile_output") or "",
        "time_seconds": float(raw["time"]) if raw.get("time") else None,
        "memory_kb": raw.get("memory"),
    }


async def run_test_cases(language: str, source_code: str, test_cases: list[dict]) -> list[dict]:
    """Runs source_code against each test case. Returns one normalized result dict per case,
    in the same order as test_cases."""
    settings = get_settings()
    semaphore = asyncio.Semaphore(settings.judge0_max_concurrent_submissions)

    async def run_one(case: dict) -> dict:
        async with semaphore:
            raw = await run_single(language, source_code, case.get("input", ""))
            result = _normalize(raw, case.get("expected_output"))
            result["is_hidden"] = bool(case.get("is_hidden", False))
            return result

    return await asyncio.gather(*(run_one(case) for case in test_cases))
