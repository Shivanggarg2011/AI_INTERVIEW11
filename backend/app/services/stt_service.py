import asyncio
import io
from functools import lru_cache

from app.config import get_settings
from app.utils.logging import get_logger

logger = get_logger(__name__)


class STTServiceError(Exception):
    pass


@lru_cache
def _get_model():
    from faster_whisper import WhisperModel

    settings = get_settings()
    logger.info(
        "Loading Faster-Whisper model '%s' (device=%s, compute_type=%s)...",
        settings.whisper_model_size,
        settings.whisper_device,
        settings.whisper_compute_type,
    )
    return WhisperModel(
        settings.whisper_model_size,
        device=settings.whisper_device,
        compute_type=settings.whisper_compute_type,
    )


def _transcribe_sync(audio_bytes: bytes) -> dict:
    model = _get_model()
    segments, info = model.transcribe(
        io.BytesIO(audio_bytes),
        beam_size=5,
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 500},
    )
    text_parts = [seg.text.strip() for seg in segments]
    text = " ".join(p for p in text_parts if p)
    return {
        "text": text,
        "language": info.language,
        "duration_seconds": info.duration,
    }


async def transcribe_audio(audio_bytes: bytes) -> dict:
    """Transcribe raw audio bytes (any container ffmpeg/av can decode: webm, wav, ogg...)."""
    if not audio_bytes:
        raise STTServiceError("No audio data provided")
    try:
        return await asyncio.to_thread(_transcribe_sync, audio_bytes)
    except Exception as exc:  # faster-whisper/av raise varied decode errors
        logger.error("Transcription failed: %s", exc)
        raise STTServiceError(f"Failed to transcribe audio: {exc}") from exc
