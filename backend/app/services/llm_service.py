import json
import re

import httpx

from app.config import get_settings
from app.utils.logging import get_logger

logger = get_logger(__name__)


class LLMServiceError(Exception):
    """Raised when the LLM backend fails or returns unparseable output."""


_JSON_BLOCK_RE = re.compile(r"\{.*\}", re.DOTALL)


def _extract_json(raw_text: str) -> dict:
    """Ollama models sometimes wrap JSON in markdown fences or add stray text.
    Pull out the first {...} block and parse it defensively."""
    text = raw_text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    match = _JSON_BLOCK_RE.search(raw_text)
    if not match:
        raise LLMServiceError(f"LLM response did not contain a JSON object: {raw_text[:300]!r}")
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError as exc:
        raise LLMServiceError(f"Failed to parse JSON from LLM response: {exc}. Raw: {raw_text[:300]!r}") from exc


async def generate_json(prompt: str, temperature: float = 0.7) -> dict:
    """Call Ollama's generate endpoint in JSON mode and return a parsed dict."""
    settings = get_settings()
    url = f"{settings.ollama_base_url.rstrip('/')}/api/generate"
    payload = {
        "model": settings.ollama_model,
        "prompt": prompt,
        "format": "json",
        "stream": False,
        "options": {"temperature": temperature},
    }

    try:
        async with httpx.AsyncClient(timeout=settings.ollama_request_timeout_seconds) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
    except httpx.HTTPError as exc:
        logger.error("Ollama request failed: %s", exc)
        raise LLMServiceError(f"Could not reach Ollama at {settings.ollama_base_url}: {exc}") from exc

    data = response.json()
    raw_text = data.get("response", "")
    if not raw_text:
        raise LLMServiceError("Ollama returned an empty response")

    return _extract_json(raw_text)
